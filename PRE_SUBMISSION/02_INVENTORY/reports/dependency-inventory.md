# Configuration & Dependency Inventory — Phase 2

**Package Manager:** `npm` (lockfile v3: `package-lock.json`)  
**Total Dependency Manifests & Config Files Audited:** 13 (`configuration-inventory.csv`)  
**Total Locked NPM Entries:** 503 (`76` runtime, `427` dev/build including `120` optional platform packages)  
**Local Installed `node_modules/` Footprint:** `17,409 files` across `347` top-level package/root entries (`238,726,878 bytes` / ~227.7 MB)

---

## 1. Runtime & Build Tooling Stack (`package.json`)

| Dependency | Declared Range | Locked Version | Category | Role |
| :--- | :--- | :--- | :--- | :--- |
| `react` | `^19.3.1` | `19.3.1` | Runtime | React 19 UI library |
| `react-dom` | `^19.3.1` | `19.3.1` | Runtime | React DOM renderer |
| `express` | `^5.3.0` | `5.3.0` | Runtime | Local HTTP/SSE server (`127.0.0.1:3579`) |
| `cors` | `^2.8.6` | `2.8.6` | Runtime | Express CORS middleware |
| `lucide-react` | `^1.72.0` | `1.72.0` | Runtime | Vector UI icon components |
| `prismjs` | `^1.30.0` | `1.30.0` | Runtime | Code syntax highlighting in previewer/inspector |
| `clsx` | `^2.1.1` | `2.1.1` | Runtime | Conditional CSS class joining |
| `tailwind-merge` | `^3.7.0` | `3.7.0` | Runtime | Tailwind CSS class conflict resolution |
| `electron` | `^45.3.1` | `45.3.1` | Desktop Shell (devDep) | Desktop runtime (`BrowserWindow`, `Tray`, `ipcMain`) |
| `electron-builder` | `^26.7.0` | `26.18.0` | Desktop Packager (devDep) | Windows x64 `dir`, `portable`, `nsis` packaging |
| `vite` | `^8.3.8` | `8.3.8` | Frontend Bundler (devDep) | Dev server (`:5173`) & production Rollup/Rolldown bundle |
| `@vitejs/plugin-react` | `^6.3.0` | `6.3.0` | Frontend Plugin (devDep) | React transform for Vite |
| `@tailwindcss/vite` | `^4.0.0` | `4.3.5` | Styling Plugin (devDep) | Native Tailwind CSS v4 Vite integration |
| `tailwindcss` | `^4.3.5` | `4.3.5` | Styling Engine (devDep) | Tailwind CSS v4 core |
| `typescript` | `^7.0.2` | `7.0.2` | Type Checker (devDep) | TypeScript compiler (`tsconfig.json`) |
| `tsx` | `^4.23.15` | `4.23.15` | TS Runner (devDep) | Executes `server/index.ts` in dev and QA scripts |
| `concurrently` | `^10.0.7` | `10.0.7` | Dev Runner (devDep) | Orchestrates parallel server, Vite, and Electron dev processes |
| `@types/*` (`cors`, `express`, `node`, `prismjs`, `react`, `react-dom`) | Various | Locked | Type Defs (devDep) | DefinitelyTyped TypeScript declarations |

*(Note: `esbuild` is used in `"build:server"` inside `package.json` via transitive dependency from `vite`/`tsx` rather than being declared directly in `devDependencies`.)*

---

## 2. NPM Scripts (`package.json`)

| Script | Command | Notes |
| :--- | :--- | :--- |
| `dev` | `concurrently -k -s first "tsx server/index.ts" "vite"` | Launches backend bridge + Vite dev server |
| `desktop` | `concurrently -k -s first "tsx server/index.ts" "vite" "electron ."` | Launches dev backend, Vite, and Electron desktop client |
| `build:server` | `esbuild server/index.ts --bundle --platform=node --target=node20 --outfile=dist-server/index.cjs --external:electron` | Bundles Express backend into single CJS file |
| `build` | `vite build` | Bundles React frontend to `dist/` |
| `build:all` | `npm run build && npm run build:server` | Full frontend + server build (used in CI) |
| `build:release` | `npm run build:all && electron-builder --win --publish never` | Builds Windows x64 `dir`, `portable`, `nsis` installers |
| `build:exe` | `npm run build:all && electron-builder --dir` | Builds unpacked `win-x64` directory only |
| `start` | `npm run desktop` | Alias for `desktop` |

**Notable Omission:** `package.json` defines **no `"test"` script**, **no ESLint/Prettier config**, and **no `"typecheck"` script**.

---

## 3. Configuration & CI/CD Files Summary

- **`tsconfig.json`:** Configured for frontend `src/` only (`include: ["src"]`, `strict: false`, `noEmit: true`). Does not check `server/` or `scripts/`.
- **`vite.config.ts`:** Sets `base: './'` for Electron `file://` asset loading and proxies `/api` to `http://127.0.0.1:3579`.
- **`tailwind.config.js`:** Legacy Tailwind v3-style config; Tailwind v4 is imported via `@import "tailwindcss";` in `src/index.css` + `@tailwindcss/vite`.
- **`.github/workflows/ci.yml`:** Triggers on `push` / `pull_request` to `main` on `windows-latest` with Node 20 (`npm ci` + `npm run build:all`). Does not run tests or `tsc`.
- **`.github/workflows/release.yml`:** Triggers on tags `v*.*.*` on `windows-latest`, builds `npm run build:release`, and uploads `dist-electron/*.exe`, `*.yml`, `*.blockmap` via `softprops/action-gh-release@v2`.
- **`electron-builder.json`:** Configures `com.windowsexplorer.desktop`, `dir`/`portable`/`nsis` x64 targets, and `signtoolOptions` pointing to gitignored `build/certificate.pfx` (contains hardcoded test certificate password `[REDACTED]`, flagged `UR-06`).
- **Windows Host Runtime Requirements:** Windows 10/11 x64, PowerShell 5.1+, WMI/CIM (`Win32_LogicalDisk`, `Win32_DiskDrive`, `Win32_Service`), Shell COM (`Shell.Application`), `.NET Microsoft.VisualBasic.FileIO`, `attrib.exe`, `reg.exe`, `msiexec.exe`, and `Get-AppxPackage` / `Remove-AppxPackage`.
- **No `.env` or secret configuration files** exist in the repository (`build/certificate.pfx` is the sole local secret artifact and is excluded).
