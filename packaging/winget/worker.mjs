// Read-only WinGet REST v1.4 adapter. No request can select the upstream URL.
const FEED = 'https://supermarsx.github.io/lg-ultragear-dimming-fix/package-feed/winget/catalog.json';
// REST adapter adapted from supermarsx/desk-switcheroo's project-owned package feed.
const PACKAGE = 'supermarsx.LGUltraGearDimmingFix';
const HOME = 'https://github.com/supermarsx/lg-ultragear-dimming-fix';
const UPGRADE_CODE = '{05CBC89B-AFFA-41E2-85FC-BBDF6BD66C39}';
const ID = /^[A-Za-z0-9][A-Za-z0-9-]*(?:\.[A-Za-z0-9][A-Za-z0-9-]*)+$/;
const VER = /^[0-9][A-Za-z0-9.+_-]{0,63}$/;
const GUID = /^\{[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\}$/i;
const ORDER = new Intl.Collator('en', { numeric: true, sensitivity: 'base' });
const MATCH = new Set(['Exact', 'CaseInsensitive', 'StartsWith', 'Substring', 'Wildcard', 'Fuzzy', 'FuzzySubstring']);
const UNSUPPORTED = ['Market', 'PackageFamilyName', 'Tag'];
const FIELDS = new Set(['PackageIdentifier', 'PackageName', 'Moniker', 'Command', 'ProductCode', 'NormalizedPackageNameAndPublisher', ...UNSUPPORTED]);

function string(v, n) {
  return typeof v === 'string' && v.length > 0 && v.length <= n && !/[\u0000-\u001f\u007f]/.test(v);
}
function validate(data) {
  if (!data || !Array.isArray(data.packages) || data.packages.length > 32) throw Error('Invalid catalog');
  const groups = new Map();
  for (const p of data.packages) {
    const versionParts = typeof p?.version === 'string' && /^(0|[1-9][0-9]{0,2})\.0\.(0|[1-9][0-9]{0,4})$/.exec(p.version);
    if (!versionParts || Number(versionParts[1]) > 255 || Number(versionParts[2]) > 65535 ||
        p.id !== PACKAGE || p.name !== 'LG UltraGear Dimming Fix' || p.publisher !== 'supermarsx' ||
        p.moniker !== 'lg-ultragear-dimming-fix' || !string(p.description, 256) || p.license !== 'MIT' ||
        p.homepage !== HOME || p.licenseUrl !== HOME + '/blob/main/license.md' ||
        !Array.isArray(p.installers) || p.installers.length !== 1) throw Error('Invalid package');
    const [i] = p.installers;
    const tail = versionParts[1] + '.' + versionParts[2] + '/lg-ultragear-dimming-fix.msi';
    if (!i || i.architecture !== 'x64' || i.type !== 'msi' || i.scope !== 'machine' ||
        ![HOME + '/releases/download/' + tail, HOME + '/releases/download/v' + tail].includes(i.url) ||
        !string(i.sha256, 64) || !/^[0-9a-f]{64}$/i.test(i.sha256) ||
        !string(i.productCode, 38) || !GUID.test(i.productCode) ||
        i.upgradeCode !== UPGRADE_CODE) throw Error('Invalid installer');
    const key = p.id.toLowerCase(), versions = groups.get(key) ?? [];
    if (versions.some(q => q.version.toLowerCase() === p.version.toLowerCase())) throw Error('Duplicate package version');
    groups.set(key, [...versions, p]);
  }
  for (const versions of groups.values()) versions.sort((a, b) => ORDER.compare(b.version, a.version));
  return groups;
}
async function boundedJSON(message, max) {
  const size = message.headers.get('content-length');
  if (size !== null && (!/^\d+$/.test(size) || Number(size) > max)) throw Error('Invalid body length');
  if (!message.body) throw Error('Missing body');
  const reader = message.body.getReader(), decoder = new TextDecoder('utf-8', { fatal: true });
  let text = '', length = 0;
  try {
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      length += value.byteLength;
      if (length > max) { await reader.cancel(); throw Error('Body too large'); }
      text += decoder.decode(value, { stream: true });
    }
    return JSON.parse(text + decoder.decode());
  } finally { reader.releaseLock(); }
}
function json(data, status = 200, headers = {}) {
  return Response.json(data, { status, headers: { 'cache-control': 'no-store', ...headers } });
}
function error(status, ErrorMessage, headers) { return json([{ ErrorCode: status, ErrorMessage }], status, headers); }
function empty() { return new Response(null, { status: 204, headers: { 'cache-control': 'no-store' } }); }

function glob(value, pattern) {
  let p = 0, v = 0, star = -1, restart = 0;
  while (v < value.length) {
    if (p < pattern.length && (pattern[p] === '?' || value[v] === pattern[p])) { p++; v++; }
    else if (pattern[p] === '*') { star = p++; restart = v; }
    else if (star >= 0) { p = star + 1; v = ++restart; }
    else return false;
  }
  while (pattern[p] === '*') p++;
  return p === pattern.length;
}
function withinOneEdit(a, b) {
  if (Math.abs(a.length - b.length) > 1) return false;
  let i = 0, j = 0, mismatches = 0;
  while (i < a.length && j < b.length) {
    if (a[i] === b[j]) { i++; j++; continue; }
    if (++mismatches > 1) return false;
    if (a.length >= b.length) i++;
    if (b.length >= a.length) j++;
  }
  return mismatches + (a.length - i) + (b.length - j) <= 1;
}
function matches(value, spec) {
  if (!value) return false;
  const { KeyWord, MatchType = 'Substring' } = spec;
  if (MatchType === 'Exact') return value === KeyWord;
  const term = KeyWord.toLowerCase(), v = value.toLowerCase();
  if (MatchType === 'CaseInsensitive') return v === term;
  if (MatchType === 'StartsWith') return v.startsWith(term);
  if (MatchType === 'Wildcard') return glob(v, term);
  if (MatchType === 'Substring' || v.length > 32 || term.length > 20) return v.includes(term);
  if (MatchType === 'FuzzySubstring') return v.includes(term) || v.split(/[ ._-]+/).some(x => withinOneEdit(x, term));
  return withinOneEdit(v, term);
}
function match(input) {
  if (!input || !string(input.KeyWord, 255) ||
      (input.MatchType !== undefined && !MATCH.has(input.MatchType)) ||
      (input.AdditionalKeyWord !== undefined && !string(input.AdditionalKeyWord, 255))) throw Error('Invalid match');
  return input;
}
function clauses(values) {
  if (values === undefined) return [];
  if (!Array.isArray(values) || values.length > 16) throw Error('Too many search clauses');
  return values.map(item => {
    if (!item || !FIELDS.has(item.PackageMatchField)) throw Error('Invalid match field');
    return [item.PackageMatchField, match(item.RequestMatch)];
  }).filter(([field]) => !UNSUPPORTED.includes(field));
}
function searchRequest(input) {
  if (!input || typeof input !== 'object' || Array.isArray(input)) throw Error('Invalid request');
  const max = input.MaximumResults ?? 0;
  if (!Number.isSafeInteger(max) || max < 0 ||
      (input.FetchAllManifests !== undefined && typeof input.FetchAllManifests !== 'boolean')) throw Error('Invalid search options');
  return { max, all: input.FetchAllManifests, query: input.Query === undefined ? null : match(input.Query),
    inclusions: clauses(input.Inclusions), filters: clauses(input.Filters) };
}
function codes(p) { return p.installers.map(i => i.productCode); }
function testField(p, field, spec) {
  const normalize = v => v.toLowerCase().replace(/[^a-z0-9]+/g, '');
  switch (field) {
    case 'PackageIdentifier': return matches(p.id, spec);
    case 'PackageName': return matches(p.name, spec);
    case 'Moniker': return matches(p.moniker, spec);
    case 'Command': return false;
    case 'ProductCode': return codes(p).some(c => matches(c, spec));
    case 'NormalizedPackageNameAndPublisher':
      return normalize(p.name) === normalize(spec.KeyWord) &&
        (spec.AdditionalKeyWord === undefined || normalize(p.publisher) === normalize(spec.AdditionalKeyWord));
    default: return false;
  }
}
function search(groups, {max, all, query, inclusions, filters}) {
  return Array.from(groups.values()).filter(versions => {
    const p = versions[0], hit = query && [p.id, p.name, p.moniker].some(v => matches(v, query));
    // Query or an inclusion can select a package; every filter must pass.
    return (all || (!query && !inclusions.length) || hit || inclusions.some(
      ([field, spec]) => versions.some(v => testField(v, field, spec)))) &&
      filters.every(([field, spec]) => versions.some(v => testField(v, field, spec)));
  }).sort((a, b) => ORDER.compare(a[0].id, b[0].id)).slice(0, max || 1000).map(versions => ({
    PackageIdentifier: versions[0].id, PackageName: versions[0].name, Publisher: versions[0].publisher,
    Versions: versions.map(p => ({ PackageVersion: p.version, ...(codes(p).length ? { ProductCodes: codes(p) } : {}) })),
  }));
}
function installer(i, p) {
  return {
    Architecture: i.architecture, InstallerType: i.type,
    InstallerUrl: i.url, InstallerSha256: i.sha256.toUpperCase(),
    Scope: i.scope, ProductCode: i.productCode,
    InstallModes: ['silent', 'silentWithProgress', 'interactive'], UpgradeBehavior: 'install',
    AppsAndFeaturesEntries: [{
      DisplayName: p.name, Publisher: p.publisher, DisplayVersion: p.version,
      ProductCode: i.productCode, UpgradeCode: i.upgradeCode, InstallerType: i.type,
    }],
  };
}
function version(p) {
  return {
    PackageVersion: p.version,
    DefaultLocale: {
      PackageLocale: 'en-US', PackageName: p.name, Publisher: p.publisher,
      ShortDescription: p.description, PackageUrl: p.homepage,
      License: p.license, LicenseUrl: p.licenseUrl, Moniker: p.moniker,
    },
    Installers: p.installers.map(i => installer(i, p)),
  };
}

export function createWorker({ catalogUrl = FEED, fetchCatalog = (...args) => globalThis.fetch(...args), now = Date.now } = {}) {
  let cache, inProgress;
  async function catalog() {
    if (cache && now() < cache.until) return cache.groups;
    if (!inProgress) inProgress = Promise.resolve().then(async () => {
      const response = await fetchCatalog(catalogUrl, {
        redirect: 'error', headers: { accept: 'application/json' },
        signal: AbortSignal.timeout(6000),
      });
      if (!response.ok) throw Error('Catalog unavailable');
      const groups = validate(await boundedJSON(response, 1048576));
      cache = { groups, until: now() + 60_000 };
      return groups;
    }).finally(() => { inProgress = null; });
    return inProgress;
  }
  return { async fetch(request) {
    const url = new URL(request.url);
    const path = url.pathname.replace(/\/$/, '').replace(/^\/api(?=\/|$)/, '');
    const key = path.toLowerCase();
    if (key === '/information') {
      if (request.method !== 'GET') return error(405, 'Method not allowed', { allow: 'GET' });
      return json({ Data: { SourceIdentifier: 'supermarsx.lg-ultragear-dimming-fix.packages', ServerSupportedVersions: ['1.4.0'],
        UnsupportedPackageMatchFields: UNSUPPORTED } }, 200, { 'cache-control': 'public, max-age=300' });
    }
    const packagePath = /^\/packageManifests\/([^/]+)$/i.exec(path);
    if (key !== '/manifestsearch' && !packagePath) return error(404, 'Not found');
    const method = packagePath ? 'GET' : 'POST';
    if (request.method !== method) return error(405, 'Method not allowed', { allow: method });
    const requested = request.headers.get('version');
    if (requested && !/^1\.4(?:\.0)?$/.test(requested)) return error(400, 'Unsupported API version');
    if (packagePath) {
      let id;
      try { id = decodeURIComponent(packagePath[1]); } catch { return error(400, 'Invalid package identifier'); }
      if (!string(id, 128) || !ID.test(id)) return error(400, 'Invalid package identifier');
      const release = url.searchParams.get('Version') ?? url.searchParams.get('version');
      const channel = url.searchParams.get('Channel') ?? url.searchParams.get('channel');
      if (release && !VER.test(release)) return error(400, 'Invalid package version');
      if (channel) return empty(); // Releases in this source have no explicit channel.
      let groups;
      try { groups = await catalog(); } catch { return error(503, 'Package catalog is temporarily unavailable'); }
      const versions = (groups.get(id.toLowerCase()) ?? []).filter(p => !release || p.version === release);
      if (!versions.length) return empty();
      return json({ Data: { PackageIdentifier: versions[0].id, Versions: versions.map(version) } });
    }
    let input, groups;
    try { input = searchRequest(await boundedJSON(request, 32768)); }
    catch { return error(400, 'Invalid manifest search'); }
    try { groups = await catalog(); } catch { return error(503, 'Package catalog is temporarily unavailable'); }
    const result = search(groups, input);
    return result.length ? json({ Data: result }) : empty();
  } };
}

export default createWorker();
