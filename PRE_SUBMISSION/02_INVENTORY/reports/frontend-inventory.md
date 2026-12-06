# Frontend Codebase Inventory — Phase 2

**Modules Covered:** `MOD-10` (Frontend Shell, API Client & Utilities), `MOD-11` (Core Explorer & Preview UI), `MOD-12` (Storage, Apps, Utilities & System UI)  
**Total Frontend Code Files:** 35 (`34` in `src/` + `index.html`)  
**Frontend Code Size:** 550,247 bytes (~12,519 lines across `src/` + `index.html`)  
**Stack Verified in Code:** React 19.3.1, TypeScript, Vite 8.3.8, Tailwind CSS v4 (`@import "tailwindcss"` + `@tailwindcss/vite`), Lucide React icons, PrismJS syntax highlighting.

---

## 1. Architecture, State Management & IPC Integration

- **Entrypoint & Root State (`src/main.tsx`, `src/App.tsx` — 1,124 lines):**
  - Uses local React hooks (`useState`, `useEffect`, `useCallback`, `useMemo`) directly in `App.tsx` and child views; **no external state library (Redux/Zustand/Context provider)** is used.
  - Manages multi-tab explorer state (`ExplorerTab[]`, `activeTabId`), per-tab navigation history, `ViewMode` switching, clipboard (`copy`/`cut`), selection sets, delete/rename modals, file properties modal, advanced preview modal, and activity drawer polling (`/api/transfers` every 3 seconds).
- **Electron IPC Usage (`src/components/Titlebar.tsx`):**
  - Accesses `window.electronAPI` exposed via `electron/preload.cjs` (`minimize`, `maximize`, `close`, `isMaximized`, `onMaximizedChange`). Gracefully falls back when run inside standard browser Vite dev mode.
- **API & SSE Client (`src/services/api.ts` — 673 lines, `src/types/index.ts` — 610 lines):**
  - Typed `ApiService` class targeting hardcoded loopback base `http://127.0.0.1:3579/api` with retry logic (`fetchWithRetry`).
  - Integrates `EventSource` SSE streaming for folder sizing (`/api/folder-sizes/stream`) and scan progress (`/api/scan/start`).
  - Contains uncommitted refactoring in the working tree (removal of duplicate `getLargeFiles` overload and duplicate `LargeFileItem` interface).

---

## 2. Complete Frontend File & Component Classification

### 2.1 Core Shell, Services, Types & Utilities (`MOD-10` — 10 files)

| Path | Size (B) | Lines | Role |
| :--- | :---: | :---: | :--- |
| `index.html` | 895 | 17 | HTML shell; loads Google Fonts CDN (`Inter`, `JetBrains Mono`) and `/src/main.tsx`. |
| `src/main.tsx` | 250 | 9 | React 19 `createRoot` mount. |
| `src/index.css` | 1,418 | 59 | Tailwind CSS v4 `@import "tailwindcss";` and One UI animations/scrollbars. |
| `src/index.d.ts` | 99 | 1 | **Untracked:** CSS/SCSS/Sass/Less module declarations (`UR-10`). |
| `src/App.tsx` | 40,034 | 1,124 | Root application shell, keyboard shortcuts, tab manager, view router, modals (**modified in working tree**). |
| `src/services/api.ts` | 27,509 | 673 | `ApiService` HTTP/SSE client (**modified in working tree**). |
| `src/types/index.ts` | 15,025 | 610 | Shared TypeScript interfaces for FS, Storage X-Ray, Apps, Utilities, ACL, Settings (**modified in working tree**). |
| `src/utils/categories.ts` | 2,357 | 69 | One UI color tokens (`#0072DE`, `#2C75FF`) and 7 file category badges. |
| `src/utils/formatters.ts` | 875 | 26 | `formatBytes`, `formatNumber`, `formatDate`. |
| `src/utils/treemap.ts` | 4,527 | 138 | Squarified treemap layout engine (`computeSquarifiedTreemap`). |

### 2.2 Core Explorer, Layout, Preview & Transfers (`MOD-11` — 14 files)

| Component | Path | Size (B) | Lines | Verified Responsibility |
| :--- | :--- | :---: | :---: | :--- |
| `Titlebar` | `src/components/Titlebar.tsx` | 4,311 | 109 | Custom frameless window bar, theme toggle, Electron window controls. |
| `Sidebar` | `src/components/Sidebar.tsx` | 27,099 | 610 | Collapsible navigation rail, drive usage cards, quick access, tool navigation. |
| `Header` | `src/components/Header.tsx` | 20,330 | 542 | Back/forward/up/refresh, breadcrumb pills, autocomplete path bar, search filter, view switcher. |
| `TabBar` | `src/components/explorer/TabBar.tsx` | 3,048 | 80 | Multi-tab strip inside window (`Ctrl+T` / `Ctrl+W`). |
| `DashboardView` | `src/components/DashboardView.tsx` | 15,458 | 335 | Storage overview hero card, segmented storage bar, drives, quick folders. |
| `EnrichedListView` | `src/components/EnrichedListView.tsx` | 12,215 | 294 | Virtualized list view with folder size bars and relative timestamps (**modified in working tree**). |
| `GridView` | `src/components/GridView.tsx` | 8,140 | 185 | Card-based grid/gallery file view. |
| `DualPaneView` | `src/components/DualPaneView.tsx` | 10,708 | 246 | F3 split dual-pane commander with cross-pane copy/move. |
| `LiveInspector` | `src/components/LiveInspector.tsx` | 17,681 | 385 | Right-hand file preview & metadata inspector (PrismJS, media, details). |
| `Modals` | `src/components/Modals.tsx` | 15,480 | 401 | `RenameModal`, `DeleteConfirmModal`, `TransferToast`, `ContextMenu`. |
| `FilePropertiesModal` | `src/components/explorer/FilePropertiesModal.tsx` | 13,436 | 285 | Win32 attributes (`ReadOnly`/`Hidden`), NTFS size on disk, SHA-256/MD5 view. |
| `AdvancedPreviewModal` | `src/components/preview/AdvancedPreviewModal.tsx` | 12,784 | 296 | Spacebar quick-look: image zoom/rotate, HTML5 audio/video, PDF, CSV grid, syntax code. |
| `ActivityCenterDrawer` | `src/components/transfers/ActivityCenterDrawer.tsx` | 5,824 | 143 | Background operations drawer with polling & cancel button (**no pause button**). |
| `DrivesView` | `src/components/drives/DrivesView.tsx` | 13,387 | 263 | Storage pool summary and per-drive quick actions. |

### 2.3 Storage Intelligence, Applications, Utilities & System UI (`MOD-12` — 11 files)

| Component | Path | Size (B) | Lines | Verified Responsibility |
| :--- | :--- | :---: | :---: | :--- |
| `StorageXRayView` | `src/components/StorageXRayView.tsx` | 31,824 | 699 | Interactive squarified treemap, Quick/Standard/Deep scan modes, SSE Pause/Resume/Cancel. |
| `DuplicateFinder` | `src/components/DuplicateFinder.tsx` | 17,776 | 404 | Duplicate clusters, Keep Newest/Oldest selection, CSV/JSON export, Recycle Bin delete. |
| `LargeFilesView` | `src/components/storage/LargeFilesView.tsx` | 19,967 | 471 | Size threshold pills (`>50MB`..`>5GB`), stale filter, multi-select Recycle Bin trash. |
| `ScanHistoryView` | `src/components/storage/ScanHistoryView.tsx` | 17,146 | 361 | Historical scan snapshots and side-by-side growth delta comparison. |
| `ApplicationsDashboard` | `src/components/applications/ApplicationsDashboard.tsx` | 30,351 | 643 | Multi-source installed app list, search/category/running filters, CSV/JSON export. |
| `ApplicationDetailsView` | `src/components/applications/ApplicationDetailsView.tsx` | 26,238 | 580 | 8-scope footprint breakdown, hierarchical app file tree, largest files, CSV export. |
| `ApplicationCompareModal` | `src/components/applications/ApplicationCompareModal.tsx` | 18,643 | 361 | Side-by-side footprint & metadata diff between two apps. |
| `DeepUninstallModal` | `src/components/applications/DeepUninstallModal.tsx` | 16,452 | 348 | Multi-step uninstall wizard, leftover category checklist, verification summary. |
| `SystemUtilitiesView` | `src/components/utilities/SystemUtilitiesView.tsx` | 59,396 | 1,269 | Unified 9-tab utilities console (Recycle Bin, Dev Cleaner, Temp, Empty Folders, Compare, Batch Rename, Checksums, Startup, Disk Benchmark) (**modified in working tree**). |
| `PermissionsView` | `src/components/permissions/PermissionsView.tsx` | 15,783 | 335 | Win32 ACL owner/group/rules table, Allow/Deny filters, CSV/JSON export. |
| `SettingsView` | `src/components/settings/SettingsView.tsx` | 23,353 | 506 | 6-tab Settings Center (Appearance, Explorer, Storage, Safety, Privacy, About). |

---

## 3. Verified Coverage Gaps & Discrepancies
- **Automated Testing:** **0 frontend tests exist** (no Vitest/Jest/Testing Library/Playwright files).
- **Transfer Pause Claim:** `ActivityCenterDrawer.tsx` supports **Cancel** (`ApiService.cancelTransfer`) and **Clear Finished**, not **Pause** (despite `README.md` claiming "pause/cancel"), and renders an indeterminate progress bar without numeric speed (`speedBytesPerSec`).
- **Styling Configuration:** Uses Tailwind CSS v4 via `src/index.css` (`@import "tailwindcss";`) and `@tailwindcss/vite`; root `tailwind.config.js` is legacy v3-style config.
