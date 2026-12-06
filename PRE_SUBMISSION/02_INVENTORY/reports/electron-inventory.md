# Electron Desktop Shell Inventory — Phase 2

**Module Covered:** `MOD-01` (Desktop Shell & IPC Runtime)  
**Desktop Code Files:** 2 (`electron/main.cjs`, `electron/preload.cjs` — `4,161 bytes`, `137 lines`)  
**Electron Asset Files:** 2 (`electron/icon.ico`, `electron/icon.png` — unverified provenance `UR-01`, `review_required`)  
**Electron Version:** `electron@45.3.1` (`package-lock.json`), packaged via `electron-builder@26.18.0`.

---

## 1. Main Process (`electron/main.cjs` — 125 lines, 3,597 bytes)

### Verified Implementation Details
1. **Backend Bridge Supervision (`startServer()`):**
   - Probes `http://127.0.0.1:3579/api/drives` on startup.
   - If unreachable (`probe.on('error')`), requires `../dist-server/index.cjs` directly inside Electron's Node process rather than spawning an external child Node process.
   - *Design Note:* Because `require(serverPath)` runs in-process, backend errors share the main Electron process lifecycle and `process.cwd()` (which affects `.cache/` relative paths depending on working directory!).
2. **Window Management (`createWindow()`):**
   - Dimensions: `1300x840` (`minWidth: 960`, `minHeight: 640`), frameless (`frame: false`, `titleBarStyle: 'hidden'`), dark background `#0B0F17`, `mainWindow.setMenu(null)`.
   - Uses `webPreferences`:
     - `preload: path.join(__dirname, 'preload.cjs')`
     - `contextIsolation: true`
     - `nodeIntegration: false`
     - **`webSecurity: false`** (important Phase 7 security audit observation — disabled presumably to allow `file://` origin calling `http://127.0.0.1:3579`).
   - Loads `http://localhost:5173` in non-packaged dev mode (`NODE_ENV !== 'production' && !app.isPackaged`), or `file://<dist>/index.html` in production.
3. **System Tray (`setupTray()`):**
   - Instantiates `Tray` with `electron/icon.png`, tooltip `"Smart Explorer & Visual Storage Analyzer"`, context menu (`Open Smart Explorer`, `Exit`), and `double-click` window restore.
4. **Application Lifecycle:**
   - Handles `app.whenReady()`, `activate`, and `window-all-closed` (`app.quit()` on Windows/Linux).

---

## 2. Preload Script & IPC Surface (`electron/preload.cjs` — 12 lines, 564 bytes)

Exposes a minimal, context-isolated bridge at `window.electronAPI` via `contextBridge.exposeInMainWorld`:

| Exposed Method | IPC Mechanism | Channel Name | Direction |
| :--- | :--- | :--- | :--- |
| `minimize()` | `ipcRenderer.send` | `window-minimize` | Renderer -> Main |
| `maximize()` | `ipcRenderer.send` | `window-maximize` | Renderer -> Main |
| `close()` | `ipcRenderer.send` | `window-close` | Renderer -> Main |
| `isMaximized()` | `ipcRenderer.invoke` | `is-maximized` | Renderer <-> Main |
| `onMaximizedChange(cb)` | `ipcRenderer.on` + cleanup | `maximized-change` | Main -> Renderer |

---

## 3. Packaging Configuration (`electron-builder.json`)

- **App ID:** `com.windowsexplorer.desktop`
- **Product Name:** `Windows File Explorer`
- **Targets (Windows x64):** `dir`, `portable`, `nsis` (non-oneClick, per-user `perMachine: false`, desktop & start menu shortcuts).
- **Bundled Files:** `dist/**/*`, `dist-server/**/*`, `electron/**/*`, `package.json`.
- **Signing Config (`signtoolOptions`):** Points to `build/certificate.pfx` with `publisherName: "Jack026"` and a hardcoded plaintext password (`[REDACTED]`, `UR-06`).

---

## 4. Gaps & Observations
- **No Automated Electron Tests:** Neither IPC handlers nor packaged `file://` + embedded `dist-server/index.cjs` loading have automated functional tests; `scripts/verify_launch.ps1` only starts `Windows File Explorer.exe` for 4 seconds and kills it.
- **`webSecurity: false`:** Present in `BrowserWindow` `webPreferences`; requires review in Phase 7 (Security Audit).
- **Local `node_modules/electron/dist` Absent:** `node_modules/electron/` contains JS wrapper, `electron.d.ts`, and `LICENSE`, while unpacked Electron runtime binaries exist in gitignored `release/Windows-File-Explorer-win-x64/`.
