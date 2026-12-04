# Release packaging (Erebix)

| Platform | Channel | Source artifact |
| --- | --- | --- |
| Windows | Installer (Inno Setup) | `Erebix-<version>-windows-x64-setup.exe` |
| macOS (Apple silicon) | Disk image | `Erebix-<version>-macos-arm64.dmg` (PyInstaller `Erebix.app`) |
| Linux (x86-64) | Tarball + `install.sh` | `Erebix-<version>-linux-x86_64.tar.gz` (PyInstaller folder) |
| macOS (and Linux) | Homebrew tap `farivarlab/tap` | `erebix-<version>.tar.gz` (sdist) |
| Windows | Scoop bucket `farivarlab` | `Erebix-<version>-windows-x64.zip` (PyInstaller bundle) |
| Any | `pip install` | wheel / sdist |

Homebrew does not run on Windows; Scoop is the closest equivalent (a "bucket"
is a Git repo of JSON manifests, the same way a tap is a Git repo of formulae).

## Cutting a release

1. Bump the version in `pyproject.toml` **and** `siemens_explorer/__init__.py`.
2. Commit, then tag and push: `git tag v0.4.0 && git push origin v0.4.0`.
3. `.github/workflows/release.yml` then:
   - builds the sdist and wheel and checks the tag matches both version strings;
   - builds the standalone Windows app with PyInstaller, launches it as a smoke
     test, zips it, and wraps it in the Inno Setup installer
     (`packaging/windows/installer.iss`), which is then silently installed,
     launched, and uninstalled;
   - builds the macOS `.app` (icon from `tools/make_icons.py` + `iconutil`),
     launches it, and wraps it in a `.dmg`;
   - builds the Linux app folder on Ubuntu 22.04, packs it with the desktop
     entry, icons and `packaging/linux/install.sh`, then installs it into a
     scratch `$HOME`, launches it, and uninstalls it;
   - installs the Homebrew formula on macOS from the fresh sdist and runs
     `brew test` (informational; it does not block the release);
   - creates a **draft** GitHub release with every artifact, `SHA256SUMS.txt`,
     and the filled-in `erebix.rb`, `erebix.json` and `raw-mri-data-explorer.json`
     (the Scoop manifest under the name used up to 0.3; see below).
   Run the workflow manually without a tag (Actions → Release → Run workflow,
   on any branch) for a dry run: everything is built and tested and kept as
   workflow artifacts, but no release is created.
4. Review the draft release and publish it. The download URLs in the formula
   and manifest only work once the release is public.
5. Publishing triggers `.github/workflows/update-packages.yml`, which pushes
   the rendered formula and manifest to the tap and bucket (below).

## Tap and bucket

The distribution repos are
[farivarlab/homebrew-tap](https://github.com/farivarlab/homebrew-tap) and
[farivarlab/scoop-bucket](https://github.com/farivarlab/scoop-bucket).

When a release is **published** (drafts and pre-releases are skipped),
`update-packages.yml` downloads its rendered `erebix.rb`, `erebix.json` and
`raw-mri-data-explorer.json`, commits them to the two repos (keeping
`Formula/raw-mri-data-explorer.rb` deleted and `formula_renames.json` mapping
the old formula name to `erebix`), and pushes. Each
repo's CI then installs the new version to check it. To push an existing
release again, run **Actions → Update package managers → Run workflow** with
its tag; a repo that is already current is left unchanged.

A release published by a workflow's own `GITHUB_TOKEN` does not trigger other
workflows, so publish from the GitHub UI or with `gh release edit TAG
--draft=false` (as yourself), or run the workflow manually afterwards.

### One-time token setup

The workflow pushes with the `PACKAGE_REPOS_TOKEN` repository secret, because
the built-in `GITHUB_TOKEN` cannot write to other repositories.

1. Create a fine-grained personal access token at
   **GitHub → Settings → Developer settings → Fine-grained tokens → Generate new token**:
   - Resource owner: **farivarlab**
   - Repository access: **Only select repositories** → `homebrew-tap`, `scoop-bucket`
   - Repository permissions: **Contents: Read and write** (Metadata: read-only is added automatically)
   - Expiration: as your organization allows; note the date, since the
     workflow fails with an authentication error once it expires.
2. Save it as a secret of this repository, either under **Settings → Secrets
   and variables → Actions → New repository secret** (name
   `PACKAGE_REPOS_TOKEN`) or with `gh secret set PACKAGE_REPOS_TOKEN --repo
   farivarlab/RAWDATA_Viewer` and paste the token when prompted.
3. Check it: run **Update package managers** manually with the latest tag.
   It should report both repos as already current.

If the token is missing or expired, copy the files by hand:

- `erebix.rb` → `homebrew-tap/Formula/erebix.rb` (keep from the `class` line down)

  ```sh
  brew install farivarlab/tap/erebix
  ```

- `erebix.json` → `scoop-bucket/bucket/erebix.json` and
  `raw-mri-data-explorer.json` → `scoop-bucket/bucket/raw-mri-data-explorer.json`

  ```powershell
  scoop bucket add farivarlab https://github.com/farivarlab/scoop-bucket
  scoop install farivarlab/erebix
  ```

  The manifest's `checkver`/`autoupdate` blocks also let Scoop's
  `checkver.ps1 -u` pick up a new release on its own.

## Renamed from Raw MRI Data Explorer (0.4)

Up to 0.3 the app was called Raw MRI Data Explorer. Existing installs move over
as follows; users' settings are copied from the old name on first launch
(`siemens_explorer/preferences.py`).

- **Windows installer:** the Inno Setup `AppId` is unchanged, so `Erebix-…-setup.exe`
  upgrades an existing install in place (in its existing folder) and deletes the
  old `Raw MRI Data Explorer.exe`, its Start-menu and desktop shortcuts, and its
  "Open with" registry entry. Fresh installs go to `…\Programs\Erebix`.
- **Homebrew:** the formula is `erebix`; `formula_renames.json` in the tap maps
  `raw-mri-data-explorer` to it, so `brew upgrade` migrates installs.
- **Scoop:** Scoop cannot rename packages. The bucket keeps
  `raw-mri-data-explorer.json`, which installs the same Erebix build (shim
  `raw-mri-data-explorer`, its own shortcut name) and whose notes ask users to
  switch with `scoop uninstall raw-mri-data-explorer; scoop install farivarlab/erebix`.
  To retire it later, stop rendering it (`tools/render_package_manifests.py`,
  `update-packages.yml`) and delete it from the bucket.
- **Linux tarball:** `install.sh` removes a `raw-mri-data-explorer` installation in
  `~/.local` before installing `erebix`.
- **macOS:** the `.dmg` contains `Erebix.app`; users delete the old
  `Raw MRI Data Explorer.app` themselves.
- **pip / source checkouts:** the `raw-mri-data-explorer` and `siemens-explorer`
  commands still exist next to `erebix`; `start.ps1` renames an old
  `Raw MRI Data Explorer.lnk` to `Erebix.lnk`. ISMRMRD exports keep the
  `RawMRIDataExplorer_Export` user parameter name so existing readers work.

## Local builds

```powershell
# Standalone Windows bundle -> dist\Erebix\
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller packaging/pyinstaller/erebix.spec --noconfirm

# Installer -> dist\Erebix-<version>-windows-x64-setup.exe (needs Inno Setup 6)
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" /DAppVersion=0.4.0 packaging\windows\installer.iss

# Render manifests against local artifacts
.\.venv\Scripts\python.exe tools/render_package_manifests.py --version 0.4.0 `
    --sdist dist/erebix-0.4.0.tar.gz `
    --windows-zip dist/Erebix-0.4.0-windows-x64.zip --out dist
```

## Notes

- The Homebrew formula installs PySide6, NumPy, pandas and h5py from their
  PyPI wheels into a private virtualenv under the Cellar. That is fine for a
  tap but not accepted by homebrew-core.
- The Windows bundle is unsigned, so SmartScreen may warn on first launch.
  The macOS app is ad-hoc signed by PyInstaller but not notarized, so
  Gatekeeper blocks the first launch until the user allows it in System
  Settings. Notarization needs an Apple Developer ID and can be added to the
  `macos-bundle` job.
- macOS builds are Apple silicon only; an Intel build would need an x86-64
  runner (or a universal2 Python) in the matrix.
  Code signing (e.g. Azure Trusted Signing) can be added to the
  `windows-bundle` job later.
- A winget manifest would need an installer (MSI/MSIX/Inno Setup) rather than
  a zip. Add one if winget distribution becomes a goal.
