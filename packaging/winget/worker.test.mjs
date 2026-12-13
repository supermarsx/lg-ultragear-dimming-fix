import assert from 'node:assert/strict';
import test from 'node:test';
import { createWorker } from './worker.mjs';

const origin = 'https://package-api.example';
const home = 'https://github.com/supermarsx/lg-ultragear-dimming-fix';
const id = 'supermarsx.LGUltraGearDimmingFix';
const code = '{08E50C48-178A-427D-B63A-9E68C046BFDF}';
const upgradeCode = '{05CBC89B-AFFA-41E2-85FC-BBDF6BD66C39}';
const makeRelease = (n, productCode = code) => ({
  id, version: '26.0.' + n, name: 'LG UltraGear Dimming Fix', publisher: 'supermarsx',
  moniker: 'lg-ultragear-dimming-fix', description: 'ICC profile utility', license: 'MIT',
  homepage: home, licenseUrl: home + '/blob/main/license.md',
  installers: [{
    architecture: 'x64', type: 'msi', scope: 'machine', sha256: 'a'.repeat(64), productCode, upgradeCode,
    url: home + '/releases/download/26.' + n + '/lg-ultragear-dimming-fix.msi',
  }],
});
const field = (PackageMatchField, KeyWord, MatchType = 'Exact') => ({
  PackageMatchField, RequestMatch: { KeyWord, MatchType },
});
function fixture(packages = [makeRelease(9)]) {
  const calls = [];
  let stamp = 0, next = () => Response.json({ packages });
  const w = createWorker({ now: () => stamp,
    fetchCatalog: async (url, opts) => { calls.push([url, opts]); return next(); } });
  const get = (path, method = 'GET', headers = { Version: '1.4.0' }) =>
    w.fetch(new Request(origin + path, { method, headers }));
  const post = (q) => w.fetch(new Request(origin + '/api/manifestSearch', {
    method: 'POST', headers: { Version: '1.4.0', 'content-type': 'application/json' },
    body: typeof q === 'string' ? q : JSON.stringify(q),
  }));
  return { get, post, calls, setTime: t => { stamp = t; }, setNext: f => { next = f; } };
}

test('source discovery negotiates v1.4 without an upstream read', async () => {
  const f = fixture();
  for (const path of ['/information', '/api/information/']) {
    const rsp = await f.get(path);
    assert.equal(rsp.status, 200);
    const { Data } = await rsp.json();
    assert.deepEqual(Data.ServerSupportedVersions, ['1.4.0']);
    assert.equal(Data.SourceIdentifier, 'supermarsx.lg-ultragear-dimming-fix.packages');
  }
  assert.equal(f.calls.length, 0);
});

test('native search by exact ID, installed package, moniker and query', async () => {
  const f = fixture();
  for (const spec of [
    { Filters: [field('PackageIdentifier', id.toLowerCase(), 'CaseInsensitive')] },
    { Inclusions: [field('ProductCode', code)] },
    { Inclusions: [field('NormalizedPackageNameAndPublisher', 'LGUltraGearDimmingFix', 'CaseInsensitive')] },
    { Inclusions: [field('Moniker', 'lg-ultragear-dimming-fix')] },
    { Query: { KeyWord: 'dimming', MatchType: 'Substring' } },
  ]) {
    const result = await f.post(spec);
    assert.equal(result.status, 200);
    const { Data } = await result.json();
    assert.deepEqual(Data[0].Versions, [{ PackageVersion: '26.0.9', ProductCodes: [code] }]);
    assert.equal(Data[0].PackageIdentifier, id);
  }
  assert.equal((await f.post({ Filters: [field('PackageIdentifier', 'wrong.package')] })).status, 204);
});

test('manifest supplies exact SHA256, scope and MSI upgrade metadata', async () => {
  const f = fixture([makeRelease(9), makeRelease(10)]);
  const { Data } = await (await f.get('/api/packageManifests/' + id.toLowerCase())).json();
  assert.deepEqual(Data.Versions.map(v => v.PackageVersion), ['26.0.10', '26.0.9']);
  const i = Data.Versions[0].Installers[0];
  assert.equal(i.Architecture, 'x64');
  assert.equal(i.InstallerType, 'msi');
  assert.equal(i.InstallerSha256, 'A'.repeat(64));
  assert.equal(i.Scope, 'machine');
  assert.equal(i.AppsAndFeaturesEntries[0].UpgradeCode, upgradeCode);
  assert.equal(i.AppsAndFeaturesEntries[0].DisplayVersion, '26.0.10');
  const older = await f.get('/packageManifests/' + id + '?Version=26.0.9');
  assert.deepEqual((await older.json()).Data.Versions.map(p => p.PackageVersion), ['26.0.9']);
  assert.equal((await f.get('/packageManifests/' + id + '?Version=26.0.7')).status, 204);
  assert.equal((await f.get('/packageManifests/' + id + '?Channel=beta')).status, 204);
});

test('no current MSI means empty search and manifest without falsely reporting an outage', async () => {
  const f = fixture([]);
  assert.equal((await f.post({})).status, 204);
  assert.equal((await f.get('/packageManifests/' + id)).status, 204);
});

test('fixed upstream, bounded cache and concurrent fetch coalescing allow release refresh', async () => {
  const f = fixture();
  const results = await Promise.all([f.get('/packageManifests/' + id + '?url=https://evil.example'), f.post({})]);
  assert(results.every(x => x.status === 200));
  assert.equal(f.calls.length, 1);
  assert.equal(f.calls[0][0], 'https://supermarsx.github.io/lg-ultragear-dimming-fix/package-feed/winget/catalog.json');
  assert.equal(f.calls[0][1].redirect, 'error');
  f.setNext(() => Response.json({ packages: [makeRelease(10)] }));
  f.setTime(60_001);
  const updated = await (await f.post({})).json();
  assert.equal(updated.Data[0].Versions[0].PackageVersion, '26.0.10');
  assert.equal(f.calls.length, 2);
});

test('bad methods, version, path and oversized/malformed requests fail without reaching catalog', async () => {
  const f = fixture();
  assert.equal((await f.get('/packageManifests/' + id, 'PUT')).status, 405);
  assert.equal((await f.get('/packageManifests/' + id, 'GET', { Version: '2.0.0' })).status, 400);
  assert.equal((await f.get('/packageManifests/%2F..')).status, 400);
  assert.equal((await f.get('/does-not-exist')).status, 404);
  assert.equal((await f.post('{')).status, 400);
  assert.equal((await f.post({ Query: { KeyWord: 'a'.repeat(33000) } })).status, 400);
  assert.equal(f.calls.length, 0);
});

test('malformed catalogs fail closed and later recover', async () => {
  for (const change of [
    { url: 'https://github.com/supermarsx/desk-switcheroo/releases/download/26.9/file.msi' },
    { sha256: 'a' }, { type: 'zip' }, { scope: 'user' }, { architecture: 'arm64' }, { upgradeCode: code },
  ]) {
    const pkg = makeRelease(9);
    const f = fixture([{ ...pkg, installers: [{ ...pkg.installers[0], ...change }] }]);
    assert.equal((await f.post({})).status, 503);
    f.setNext(() => Response.json({ packages: [pkg] }));
    assert.equal((await f.post({})).status, 200);
  }
  const f = fixture();
  f.setNext(() => { throw Error('Upstream timeout'); });
  assert.equal((await f.post({})).status, 503);
  f.setNext(() => Response.json({ packages: [makeRelease(9)] }));
  assert.equal((await f.post({})).status, 200);
});
