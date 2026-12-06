# Backend Codebase Inventory — Phase 2

**Modules Covered:** `MOD-02` through `MOD-09`  
**Total Backend Source Files (`server/`):** 17 TypeScript files (`229,653 bytes`, `5,361 lines`)  
**Runtime Architecture:** Node.js + Express 5.3.0 bundled via `esbuild` into CommonJS `dist-server/index.cjs` (externalizing `electron`), binding exclusively to `127.0.0.1:3579`.  
**Database Integration:** **None.** Persistence uses flat JSON files under `.cache/` (`storage-cache.json`, `storage-history.json`, `settings.json`) and registry backups under `%USERPROFILE%\.smart-explorer\registry-backups\`. Claims of SQLite in `FEATURE-COMPLETION-MATRIX.md` are inaccurate.

---

## 1. Backend Module File Inventory

| Module | File Path | Size (B) | Lines | Primary Exports & Responsibility |
| :--- | :--- | :---: | :---: | :--- |
| `MOD-02` | `server/index.ts` | 43,512 | 1,193 | Express app, `cors()`, `express.json()`, ~55 REST/SSE endpoints, HTTP 206 media streaming, boot initialization (**clean in working tree**). |
| `MOD-02` | `server/types.ts` | 2,747 | 111 | Shared backend DTOs (`DriveInfo`, `FileItem`, `DirectoryListing`, `TreemapNode`, `StorageXRayReport`, `DuplicateGroup`). |
| `MOD-03` | `server/explorer-engine.ts` | 21,415 | 587 | `PathAutocomplete`, `AdvancedSearchEngine`, `FilePropertiesEngine`, `TransferManager`, `UndoManager`. |
| `MOD-04` | `server/windows-bridge.ts` | 7,602 | 189 | `WindowsBridge` (`getDrives`, `getUserDirectories`, `moveToRecycleBin`, `openInDefaultApp`, `revealInExplorer`, `openInTerminal`, `openInVSCode`, `checkProject`). |
| `MOD-04` | `server/powershell-runner.ts` | 815 | 22 | `runPowerShellScript` via `execFile('powershell.exe', [..., '-EncodedCommand', base64])`. |
| `MOD-05` | `server/security.ts` | 3,360 | 81 | `validateAndSanitizePath`, `isProtectedSystemPath`, `sanitizeFileName`. |
| `MOD-06` | `server/scanner.ts` | 23,480 | 615 | `Scanner` (folder sizing, X-Ray treemap, dev bloat detection, SHA-256 duplicates), `CATEGORY_COLORS`, `formatBytes`, `getFileCategory` (**modified in working tree**). |
| `MOD-06` | `server/scan-manager.ts` | 15,667 | 418 | `ScanSession` (`EventEmitter` with Quick/Standard/Deep modes, pause/resume/cancel) & `ScanManager` (**modified in working tree**). |
| `MOD-06` | `server/cache.ts` | 3,339 | 94 | `StorageCache` (in-memory `Map` + 10-min TTL + debounced `.cache/storage-cache.json`). |
| `MOD-06` | `server/scan-history.ts` | 7,323 | 201 | `ScanHistoryEngine` (`.cache/storage-history.json` persistence & `compare` delta math). |
| `MOD-07` | `server/applications/discovery.ts` | 15,979 | 346 | `AppDiscovery` (Registry x64/WOW64/HKCU + AppX discovery, PID matching, launch, CSV/JSON export). |
| `MOD-07` | `server/applications/footprint.ts` | 17,352 | 416 | `AppFootprintAnalyzer` (8-scope disk measurement, file tree with ownership confidence, largest files, compare). |
| `MOD-07` | `server/applications/uninstaller.ts` | 14,396 | 376 | `AppUninstaller` (pre-uninstall plan, official uninstall dispatch, leftover scan, `.reg` backup, Recycle Bin cleanup). |
| `MOD-07` | `server/applications/types.ts` | 4,149 | 167 | Domain types (`InstalledApp`, `AppStorageBreakdown`, `UninstallPlan`, `LeftoverCandidate`, etc.). |
| `MOD-08` | `server/utilities/index.ts` | 39,061 | 1,032 | 10 utility classes (`LargeFileFinder`, `EmptyFolderFinder`, `TempFileAnalyzer`, `FolderComparator`, `BatchRenameEngine`, `FileChecksumTool`, `StartupManager`, `DiskHardwareAnalyzer`, `RecycleBinManager`, `DevCleaner`). |
| `MOD-09` | `server/permissions-engine.ts` | 5,193 | 148 | `PermissionsEngine` (`Get-Acl` parser, `fs.access` R/W/X test, CSV/JSON export). |
| `MOD-09` | `server/settings-engine.ts` | 4,263 | 128 | `SettingsEngine` (`.cache/settings.json` persistence, defaults merge, reset). |

---

## 2. Express Endpoint Surface (`server/index.ts`)

`server/index.ts` mounts **60 route registrations** across 9 functional groups (some sharing path aliases like `/api/recycle-bin` and `/api/utils/recycle-bin`):
- **Core Explorer & File Ops:** `GET /api/drives`, `GET /api/directory`, `GET /api/search`, `GET /api/path-autocomplete`, `POST /api/search/deep`, `POST /api/file-action` (`open`, `reveal`, `openTerminal`, `openVSCode`, `delete`/`trash`, `rename`, `createFolder`, `createFile`, `duplicate`, `copy`, `move`), `GET /api/file-properties`, `POST /api/set-attributes`, `GET /api/transfers`, `POST /api/transfers/cancel`, `POST /api/transfers/clear`, `POST /api/undo`, `POST /api/redo`, `GET /api/preview` (supports HTTP `206` Range requests + first-500-line text preview).
- **Storage X-Ray, Cache & Scan History:** `GET /api/folder-sizes` & `/stream` (SSE), `GET /api/scan/start` (SSE), `POST /api/scan/pause`, `POST /api/scan/resume`, `POST /api/scan/cancel`, `GET /api/storage-xray`, `GET /api/large-files`, `GET /api/duplicates`, `GET /api/cache/stats`, `POST /api/cache/clear`, `GET /api/scan-history`, `/by-path`, `/compare`, `DELETE /api/scan-history/:id`, `POST /api/scan-history/clear`.
- **Applications Intelligence:** `GET /api/apps`, `GET /api/apps/:id/footprint`, `GET /api/apps/:id/tree`, `GET /api/apps/:id/largest-files`, `POST /api/apps/uninstall/prepare`, `/execute`, `/leftovers`, `/clean`, `POST /api/apps/:id/launch`, `/open-location`, `GET /api/apps/compare`, `GET /api/apps/export`.
- **Utilities, Recycle Bin, Startup & Benchmarks:** `GET /api/utils/large-files`, `GET/POST /api/utils/empty-folders(/clean)`, `GET/POST /api/utils/temp-files(/clean)`, `GET /api/utils/compare-folders`, `POST /api/utils/batch-rename/preview|apply`, `GET /api/utils/checksum`, `GET/POST /api/utils/startup(/toggle|/export|/open-location)`, `GET /api/utils/disks-info`, `POST /api/drives/benchmark`, `GET/POST /api/recycle-bin(/restore|/empty)`, `GET/POST /api/dev-cleaner(/clean)`.
- **Permissions & Settings:** `GET /api/permissions`, `GET /api/permissions/export`, `GET/POST /api/settings(/reset|/clear-cache)`.

---

## 3. Architectural Observations & Gaps
1. **Unused Security Imports in Router:** `server/index.ts` imports `validateAndSanitizePath` and `isProtectedSystemPath` at line 36, but neither function is invoked in route handlers directly (`isProtectedSystemPath` is enforced inside `WindowsBridge.moveToRecycleBin`, while `validateAndSanitizePath` and `sanitizeFileName` are uncalled in routes).
2. **Type-Checking Scope:** `tsconfig.json` includes `["src"]` only; `server/` is bundled via `esbuild` without a `tsc` typecheck step.
3. **Uncommitted Working Tree Changes:** `server/scanner.ts` (adds `StorageCache` fast-path returning empty treemap children/categories/largestFiles/bloatItems on cache hit) and `server/scan-manager.ts` (O(1) queue index refactor in `shallowMeasureFolder`) contain uncommitted edits requiring Phase 5 verification.
4. **Cache Implementation vs Documentation:** `StorageCache` uses a TTL-checked `Map` (`10 * 60 * 1000` ms), not an LRU eviction cache as described in `release/` docs.
