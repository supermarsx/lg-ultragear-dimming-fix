# Contributing to LG UltraGear Dimming Fix

Focused fixes, clear docs, and real monitor observations are welcome. This is a maintainer-led project: [@supermarsx](https://github.com/supermarsx) has final say about direction and what merges. A working patch isn't necessarily a change the project wants to maintain. You're free to fork under the [MIT license](license.md).

## Start with the problem

- **Bug report:** Search [GitHub Issues](https://github.com/supermarsx/lg-ultragear-dimming-fix/issues) first. Include the app version, exact monitor model, Windows build, HDR/SDR, connection, and whether you used profile-only or the service. Remove serial numbers and other private details. Use the [security policy](security.md) for vulnerabilities.
- **Small fix:** Open a focused pull request against `main`. A separate issue isn't needed for typos or straightforward fixes.
- **Bigger change:** Open an issue first for large refactors, new dependencies, defaults that change real monitor behavior, and changes to elevation, the service or the install flow. Describe the smallest change that would solve the problem.

## Before opening a pull request

1. Explain what changes, why it is needed, and how you checked it. Keep unrelated changes out of the PR.
2. Follow [Build from source](docs/build.md). For Rust changes, run formatting, Clippy, and tests on Windows. For docs changes, run the strict docs build. Say which checks you couldn't run.
3. For profile or DDC/CI changes, distinguish automated checks from real-display testing. Describe your test display, how to revert the change, and whether it alters defaults. Don't present an untested device or firmware combination as supported.
4. Don't commit binaries, system logs, personal monitor profiles, or credentials. Only contribute material you have the right to submit under the project's [MIT license](license.md).

Review is about correctness, fit, and maintenance cost. The maintainer can ask for changes, defer, or close a PR. Follow the [code of conduct](code_of_conduct.md).
