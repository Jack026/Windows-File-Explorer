# License Audit — Phase 1

**Project:** Windows File Explorer & Storage Intelligence Platform (`smart-explorer`)  
**Audit Date:** 2026-12-06

---

## 1. Project License Verification

- **License File:** `LICENSE` (21 lines, UTF-8, tracked in Git since commit `7fa66f5c`).
- **License Type:** **MIT License** (`SPDX: MIT`).
- **Copyright Line:** `Copyright (c) 2026 Jack026`.
- **`package.json` Field:** `"license": "MIT"`.
- **`package-lock.json` Root Entry:** `"license": "MIT"`.
- **`README.md` Notice:** Badge `[License: MIT]` and section `## License: Released under the MIT License`.

**Assessment:** The project's declared license is internally consistent across `LICENSE`, `package.json`, `package-lock.json`, and `README.md`.

---

## 2. Source Code & Header Compliance

- Case-sensitive scan across all tracked source files in `src/`, `server/`, `electron/`, and `scripts/` found **zero** embedded third-party copyright headers, vendored library copies, or conflicting license notices.
- All original project code is covered by the root `LICENSE` file; no per-file SPDX headers are currently used.

---

## 3. Third-Party Dependency License Inventory (`package-lock.json`)

Inspection of `package-lock.json` (`lockfileVersion: 3`) identified **503 total locked package entries** (0 entries with missing license fields):

### 3.1 Direct Dependencies (`package.json`: 23 packages)

| Scope | Count | Packages & Locked Versions | Licenses |
| :--- | :---: | :--- | :--- |
| **Runtime (`dependencies`)** | 8 | `clsx@2.1.1`, `cors@2.8.6`, `express@5.3.0`, `prismjs@1.30.0`, `react@19.3.1`, `react-dom@19.3.1`, `tailwind-merge@3.7.0` (`MIT`); `lucide-react@1.72.0` (`ISC`) | 7 `MIT`, 1 `ISC` |
| **Development (`devDependencies`)** | 15 | `@tailwindcss/vite@4.3.5`, `@types/cors@2.8.19`, `@types/express@5.0.6`, `@types/node@26.6.6`, `@types/prismjs@1.26.6`, `@types/react@19.3.0`, `@types/react-dom@19.3.0`, `@vitejs/plugin-react@6.3.0`, `concurrently@10.0.7`, `electron@45.3.1`, `electron-builder@26.18.0`, `tailwindcss@4.3.5`, `tsx@4.23.15`, `vite@8.3.8` (`MIT`); `typescript@7.0.2` (`Apache-2.0`) | 14 `MIT`, 1 `Apache-2.0` |

*(Note: `package.json` specifies `"electron-builder": "^26.7.0"`, which resolved to `26.18.0` in `package-lock.json`.)*

### 3.2 Full Lockfile License Distribution (All 503 Entries)

| SPDX License Expression | Total Entries | Runtime (`dev: false`) | Dev/Build (`dev: true`) | Compatibility with MIT Project |
| :--- | :---: | :---: | :---: | :--- |
| `MIT` | 391 | 70 | 321 | Compatible (permissive) |
| `ISC` | 39 | 5 | 34 | Compatible (permissive) |
| `Apache-2.0` | 29 | 0 | 29 | Compatible (permissive; includes patent clause & notice obligations if redistributed) |
| `MPL-2.0` | 12 | 0 | 12 | `lightningcss` (1.33.0) + 11 optional platform binary packages (`dev: true` via `@tailwindcss/node` and `vite`). Weak file-level copyleft; not bundled into runtime JS. |
| `BSD-3-Clause` | 11 | 1 | 10 | Compatible (permissive; includes 1 runtime dependency) |
| `BlueOak-1.0.0` | 9 | 0 | 9 | Compatible (permissive modern license used by `tar`, `graceful-fs`, `minimatch`, `minipass`, `sax`, `chownr`, `isexe`, all `dev: true`) |
| `BSD-2-Clause` | 5 | 0 | 5 | Compatible (permissive) |
| `0BSD` | 2 | 0 | 2 | Compatible (public-domain equivalent) |
| `Python-2.0` | 1 | 0 | 1 | `argparse@2.0.1` (`dev: true` via `js-yaml`) |
| `WTFPL` | 1 | 0 | 1 | `truncate-utf8-bytes@1.0.2` (`dev: true` via `sanitize-filename` <- `builder-util`) |
| `WTFPL OR ISC` | 1 | 0 | 1 | `sanitize-filename@1.6.5` (`dev: true` via `builder-util`; `ISC` option may be elected) |
| `(MIT OR CC0-1.0)` | 1 | 0 | 1 | `type-fest@0.13.1` (`dev: true` optional via `serialize-error`) |
| `(WTFPL OR MIT)` | 1 | 0 | 1 | `utf8-byte-length@1.0.5` (`dev: true` via `truncate-utf8-bytes`) |
| **Total** | **503** | **76** | **427** | **Zero copyleft/GPL/AGPL licenses detected** |

---

## 4. Bundled Desktop Runtime & Binary Redistribution Notices

When packaged with `electron-builder` (observed locally in untracked `release/Windows-File-Explorer-win-x64/`):

1. **Electron (`LICENSE.electron.txt`, 1,096 bytes):** MIT License (`Copyright (c) Electron contributors`, `Copyright (c) 2013-2020 GitHub Inc.`). Notice file is also present in `node_modules/electron/LICENSE`.
2. **Chromium & Embedded Components (`LICENSES.chromium.html`, 5,705,935 bytes):** Contains mandatory third-party copyright notices for Chromium, V8, Blink, FFmpeg (`ffmpeg.dll`), ICU (`icudtl.dat`), ANGLE/DirectX compiler (`dxcompiler.dll`, `d3dcompiler_47.dll`), SwiftShader/Vulkan (`vk_swiftshader.dll`, `vulkan-1.dll`), and embedded open-source libraries.
3. **Distribution Obligation:** If compiled Electron binaries or installers are ever distributed alongside or via releases, `LICENSE.electron.txt` and `LICENSES.chromium.html` must remain included (currently handled automatically by `electron-builder` inside `release/Windows-File-Explorer-win-x64/`). For a **source-code & engineering-artifacts dataset**, raw compiled Chromium/Electron binaries should normally be excluded (matching `.gitignore`), avoiding binary redistribution obligations while retaining notice documentation.

---

## 5. External Fonts, Design References, and Native APIs

| Item | Location | License / Rights Status | Audit Note |
| :--- | :--- | :--- | :--- |
| **Google Fonts (`Inter`, `JetBrains Mono`)** | `index.html` (lines 9–11) | Unbundled external CSS/font CDN (`fonts.googleapis.com`) | Fonts are not vendored in the repo; normally SIL Open Font License 1.1 upstream. Offline builds fall back to system fonts. |
| **Samsung One UI 7/8 Design References** | `README.md`, `reports/*.md`, `release/*.md`, UI comments | Design inspiration & trademark reference | References Samsung One UI visual style and `#0072DE` blue. Ensure dataset documentation makes clear there is no affiliation or endorsement by Samsung Electronics. |
| **Comparative Product Mentions** | `README.md` (`WizTree`, `WinDirStat`, `Revo Uninstaller`) | Nominative comparative reference | Used solely for feature comparison in `README.md`. |
| **Windows OS / Win32 / COM / .NET APIs** | `server/windows-bridge.ts`, `server/permissions-engine.ts`, `server/applications/*.ts`, `scripts/*.ps1` | Host OS API calls (not redistributed) | Invokes built-in Windows PowerShell, CIM/WMI, Registry, AppX, and `Microsoft.VisualBasic.FileIO` on the user's host OS. |
| **GitHub Actions** | `.github/workflows/ci.yml`, `.github/workflows/release.yml` | External CI actions (`actions/checkout@v4`, `actions/setup-node@v4`, `softprops/action-gh-release@v2`) | Referenced in CI workflow definitions; not vendored. |
