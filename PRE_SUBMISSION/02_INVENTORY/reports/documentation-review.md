# Documentation & Engineering Reports Review — Phase 2

**Scope:** All 26 documentation/report files (`README.md`, `LICENSE`, `resources/icons/README.txt`, 13 files in `release/*.md`, 10 files in `reports/*.md`)  
**Policy:** No existing documentation files were modified in Phase 2. Discrepancies between documentation claims and verified source code are logged below for evaluation in later phases.

---

## 1. Document Portfolio Overview

| Group | File Count | Total Lines | Total Bytes | Purpose |
| :--- | :---: | :---: | :---: | :--- |
| **Root Docs** (`README.md`, `LICENSE`) | 2 | 176 | 10,821 | Project overview, keyboard shortcuts, build/QA commands, MIT license |
| **Asset Doc** (`resources/icons/README.txt`) | 1 | 11 | 554 | Icon pack structure & usage (`UR-01`) |
| **Release Docs** (`release/*.md`) | 13 | 986 | 66,812 | Architecture, feature matrix, security, performance, known limitations, build & Phase 1–6 release reports |
| **Engineering Reports** (`reports/*.md`) | 10 | 680 | 38,990 | Phase 1 audit, cleanup, duplicates, QA testing, app inventory, footprint, uninstall, leftovers, safety, performance |
| **Total** | **26** | **1,853** | **117,177** | **24 Markdown files + `LICENSE` + `README.txt`** |

---

## 2. Verified Documentation-vs-Code Discrepancies, Duplicates & Outdated Claims

| Severity | Document(s) | Claimed in Documentation | Verified Reality in Code / Repo |
| :--- | :--- | :--- | :--- |
| **High** | `release/SECURITY-AUDIT-REPORT.md`, `release/PHASE6-RELEASE-REPORT.md`, `README.md` | *"All PowerShell calls throughout the application ... execute via UTF-16LE Base64 `-EncodedCommand`"* and *"0 Critical / 0 High / 0 Medium Vulnerabilities"* | `server/applications/uninstaller.ts` (lines 92, 208, 319, 337) invokes `execAsync('powershell -NoProfile ... -Command ...')` and `reg export` using raw string interpolation rather than `runPowerShellScript`. Also `validateAndSanitizePath` is imported in `server/index.ts` (line 36) without route call sites, and `electron/main.cjs` sets `webSecurity: false`. |
| **Medium** | `release/FEATURE-COMPLETION-MATRIX.md` (Row 12), `release/PROJECT-ARCHITECTURE-REPORT.md` | *"Persistent SQLite/JSON scan history snapshots"* & *"Persistent LRU disk & memory storage cache"* | **No SQLite dependency or database exists**; `ScanHistoryEngine` uses flat `.cache/storage-history.json`. `StorageCache` uses a TTL-checked JS `Map` (10-min expiry), not an LRU eviction policy. |
| **Medium** | `README.md` (line 21), `release/PHASE1-RELEASE-REPORT.md` (line 64), `release/FEATURE-COMPLETION-MATRIX.md` (Row 6) | *"Floating transfer drawer with real-time transfer speeds, progress bars, pause/cancel"* / *"Asynchronous chunked transfer manager"* | `TransferManager` (`server/explorer-engine.ts`) and `ActivityCenterDrawer.tsx` support **Cancel** and **Clear Finished** only — **no Pause/Resume** exists on transfers (`pause`/`resume` exist on `ScanManager` only). `ActivityCenterDrawer` displays an indeterminate progress bar and does not render `speedBytesPerSec`. |
| **Medium** | `reports/LEFTOVER-CLEANUP-REPORT.md`, `reports/UNINSTALL-REPORT.md`, `release/FINAL-BUILD-REPORT.md` | Claims Win32 `SHFileOperationW` COM wrapper and weighted numeric heuristic score (`+0.40`, `-0.80`, threshold `>= 0.65`) | `WindowsBridge.moveToRecycleBin` executes `.NET` `[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile/DeleteDirectory` via PowerShell (`SendToRecycleBin`); `AppUninstaller.categorizePathForCleanup` uses deterministic regex path rules (`if/else`), not a numeric scoring formula. |
| **Medium** | `reports/SAFETY-TEST-REPORT.md` | Lists automated safety test suite `ST-01`..`ST-06` and claims protected roots include `%USERPROFILE%\Desktop`, `Documents`, `OneDrive`, `SysWOW64`, `Common Files` | No test file implements `ST-01`..`ST-06` in `scripts/`. `server/security.ts` guards `WINDIR` (which covers subdirs `SysWOW64`/`WinSxS`), `Program Files`, `ProgramData`, drive roots, and kernel files; user-data/Common Files protections are regex heuristics in `AppUninstaller.categorizePathForCleanup` only. |
| **Medium** | `release/PERFORMANCE-REPORT.md` & `reports/PERFORMANCE-REPORT.md` | Two separate files both titled Performance Report (`4,030 MB/s` vs `4,180 MB/s`, `29` vs `25` startup items, `14.2 MB heap` vs `~68 MB RAM idle`), plus `reports/FOOTPRINT-ANALYSIS-REPORT.md` examples (`VoiceStudio`, `Docker Desktop`, `Android Studio`) | Duplicate performance report coverage across `release/` and `reports/`. `DiskHardwareAnalyzer.benchmarkDrive` repeatedly reads `kernel32.dll` (cached OS page reads), explaining multi-GB/s throughput figures. No raw benchmark CSV/JSON logs or CPU/RAM profiler scripts exist in repo. |
| **Low/Medium** | `release/BUILD-REPORT.md`, `release/FINAL-BUILD-REPORT.md`, `release/PHASE2..5-RELEASE-REPORT.md` | Report historical Nov 13 portable EXE sizes (`107.4 MB`, `108.31 MB`, `113.59 MB`) and `250.14 MB` unpacked executable without `Setup.exe` | Local disk artifacts on Nov 14 include `Windows-File-Explorer.exe` (`113,605,824` bytes) and `Windows-File-Explorer-Setup.exe` (`125,841,384` bytes). Historical test counts (`14/14`, `30/30`, `39/39`, `49/49`, `59/59`) reflect earlier phase milestones prior to uncommitted working-tree edits. |
| **Low** | `reports/CLEANUP-REPORT.md` | States obsolete configs removed (`postcss.config.js`), cites `electron-builder (26.7.0)`, and contains a hardcoded local workstation path in Section 4 (`C:\Users\...\exploer\`) | `tailwind.config.js` (legacy v3-style config) still exists alongside Tailwind v4 `@tailwindcss/vite`; `package-lock.json` locks `electron-builder` `26.18.0`; local user path must be redacted in Phase 10 (`review_required`). |
| **Low** | `release/KNOWN-LIMITATIONS.md` | Lists *"Multi-Tabbed Explorer Windows"* under Future Roadmap | Single-window multi-tab browsing (`TabBar.tsx`, `Ctrl+T`/`Ctrl+W`) is already implemented in `src/App.tsx`; only separate multi-window OS tabs are absent. |
| **Low** | `release/PHASE1-RELEASE-REPORT.md` | Mentions *"Ultimate Master Prompt V2"* (line 13) | Documentary AI-assisted/prompt-driven provenance indicator (carried from Phase 1 `UR-04`). |

---

## 3. Summary Assessment
The documentation suite is unusually thorough for an open-source desktop repository (24 Markdown files), but several reports appear to have been generated alongside phased development without full cross-file reconciliation after refactoring. For Hashlist submission, explicitly documenting these verified doc-vs-code discrepancies preserves engineering integrity and provides high-value requirements-traceability evidence.
