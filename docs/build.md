# Build from source

Use a Windows machine with [Rust and Cargo](https://rustup.rs/) and the MSVC C++ build tools and Windows SDK. The application uses Windows APIs; a Linux build is not a substitute for testing native behavior.

```powershell
git clone https://github.com/supermarsx/lg-ultragear-dimming-fix.git
cd lg-ultragear-dimming-fix
cargo fmt --all -- --check
cargo clippy --all-targets --all-features -- -D warnings
cargo test --all-targets
cargo build --release
```

The executable is `target\release\lg-ultragear-dimming-fix.exe`. To assemble the same EXE, ZIP, MSI and checksum manifest used in CI, install the WiX 5.0.2 CLI and run `.\scripts\package.ps1`. Its output is under `dist\`.

Check real profile associations and display events on a disposable Windows setup or a test display. Automated tests don't show whether your monitor firmware will dim.

## Build the documentation

With Python 3.12 in a virtual environment:

```powershell
python -m pip install -r .github/docs-requirements.txt
zensical build --strict --clean
zensical serve
```

Open the local address printed by `serve`. Source lives in `docs/`; the navigation and theme are in `mkdocs.yml`.

## Releases

The app's Windows CI formats, lints, tests, type-checks and packages the native executable. On eligible `main` or `master` pushes it bumps `VERSION`, tags the commit and uploads the standalone EXE, ZIP, Windows x64 MSI, version file and `SHA256SUMS.txt`. Before tagging, CI installs and removes the exact MSI on a disposable Windows runner and validates the manifest. Docs-only updates can use the `[skip release]` marker to keep the app release unchanged while the docs workflow runs independently.
