"""
Generates all Phase 2 structured inventory files (CSV and JSON) under
PRE_SUBMISSION/02_INVENTORY/ using the read-only inventory.py scanner.
"""

from __future__ import annotations

import csv
import json
import re
import sys
sys.dont_write_bytecode = True
from pathlib import Path
from typing import Dict, List

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import inventory  # noqa: E402


MODULE_DEFINITIONS = [
    {
        "module_id": "MOD-01",
        "module_name": "Desktop Shell & IPC Runtime",
        "main_directory": "electron",
        "layer_classification": "Desktop (Electron Main & Preload)",
        "primary_responsibility": "Frameless BrowserWindow creation, system tray lifecycle, backend HTTP probe/startup, and context-isolated window IPC.",
        "dependencies": "electron, path, http",
        "related_test_files": "scripts/verify_launch.ps1 (process launch smoke check only)",
        "related_documentation": "reports/PROJECT-AUDIT.md; reports/CLEANUP-REPORT.md; release/PROJECT-ARCHITECTURE-REPORT.md",
        "verified_functionality": "Frameless window, maximize/minimize/close IPC, tray menu, auto-start dist-server/index.cjs if 127.0.0.1:3579 inactive.",
        "missing_test_coverage": "No automated unit/integration tests for Electron IPC channels, tray menu, or production packaging startup errors.",
    },
    {
        "module_id": "MOD-02",
        "module_name": "API Gateway & HTTP/SSE Server",
        "main_directory": "server",
        "layer_classification": "Backend (Express HTTP/SSE Server)",
        "primary_responsibility": "Express 5 REST & SSE server on 127.0.0.1:3579 routing ~55 endpoints, HTTP 206 media range streaming, and boot initialization.",
        "dependencies": "express, cors, fs, path, os, all server engines",
        "related_test_files": "scripts/run_qa_tests.ts; scripts/test_phase1_core.ts..test_phase6_performance_security.ts",
        "related_documentation": "release/PROJECT-ARCHITECTURE-REPORT.md; release/PHASE1-RELEASE-REPORT.md..PHASE6-RELEASE-REPORT.md",
        "verified_functionality": "Loopback bind 127.0.0.1:3579, CORS, JSON parsing, HTTP 206 partial-content streaming, file-action dispatcher, SSE streams.",
        "missing_test_coverage": "No negative schema validation tests across most routes; validateAndSanitizePath imported but not wired to routes.",
    },
    {
        "module_id": "MOD-03",
        "module_name": "Core File Explorer & Operations Engine",
        "main_directory": "server",
        "layer_classification": "Backend (Filesystem & Operations)",
        "primary_responsibility": "Path autocomplete, deep recursive filtered search, NTFS 4KB cluster properties & Win32 attributes, transfer queue, and 50-step Undo/Redo stack.",
        "dependencies": "fs, path, crypto, server/powershell-runner.ts, server/windows-bridge.ts",
        "related_test_files": "scripts/test_phase1_core.ts; scripts/run_qa_tests.ts",
        "related_documentation": "release/PHASE1-RELEASE-REPORT.md; release/FEATURE-COMPLETION-MATRIX.md",
        "verified_functionality": "Wildcard/size/type/date/content search, cluster size calculation, attrib +/-R/+H toggling, undo/redo, transfer tracking & cancel.",
        "missing_test_coverage": "Transfer pause/resume does not exist in code (only cancel); TransferManager progress bytes not updated during fs.cp/fs.rename.",
    },
    {
        "module_id": "MOD-04",
        "module_name": "Windows OS Bridge & PowerShell Execution",
        "main_directory": "server",
        "layer_classification": "Backend / Windows Integration",
        "primary_responsibility": "Base64 UTF-16LE PowerShell execution, Win32_LogicalDisk CIM drive queries, VisualBasic FileIO Recycle Bin routing, Explorer/Terminal/VS Code launchers.",
        "dependencies": "child_process, fs, os, path, server/security.ts",
        "related_test_files": "scripts/run_qa_tests.ts; scripts/test_phase6_performance_security.ts",
        "related_documentation": "release/SECURITY-AUDIT-REPORT.md; reports/SAFETY-TEST-REPORT.md; release/PROJECT-ARCHITECTURE-REPORT.md",
        "verified_functionality": "EncodedCommand PowerShell runner, CIM disk enumeration (with synthetic C: fallback), SendToRecycleBin COM call, Explorer/PS/Code spawn.",
        "missing_test_coverage": "Fallback synthetic drive branch untested; openInTerminal/openInVSCode/openInDefaultApp untested automatically.",
    },
    {
        "module_id": "MOD-05",
        "module_name": "Security & Path Validation",
        "main_directory": "server",
        "layer_classification": "Backend (Security Guards)",
        "primary_responsibility": "Null-byte rejection, path.resolve normalization, protected Windows system path blocking, and illegal filename character sanitization.",
        "dependencies": "path, os",
        "related_test_files": "scripts/test_phase6_performance_security.ts",
        "related_documentation": "release/SECURITY-AUDIT-REPORT.md; release/PHASE6-RELEASE-REPORT.md",
        "verified_functionality": "Protects WINDIR, System32, Program Files, ProgramData, drive roots, and paging/boot kernel files in moveToRecycleBin.",
        "missing_test_coverage": "validateAndSanitizePath & sanitizeFileName are not invoked in server/index.ts routes; path.resolve permits ../ outside root.",
    },
    {
        "module_id": "MOD-06",
        "module_name": "Storage Scanner, Cache & Scan Lifecycle",
        "main_directory": "server",
        "layer_classification": "Backend (Storage Intelligence)",
        "primary_responsibility": "Recursive directory scanning, MIME categorization, dev bloat detection, SHA-256 duplicate clustering, SSE pause/resume/cancel sessions, JSON cache & history.",
        "dependencies": "fs, path, crypto, events, server/windows-bridge.ts",
        "related_test_files": "scripts/test_phase2_storage.ts; scripts/test_scan_lifecycle.ts; scripts/run_qa_tests.ts",
        "related_documentation": "release/PHASE2-RELEASE-REPORT.md; reports/DUPLICATE-REPORT.md; release/FEATURE-COMPLETION-MATRIX.md",
        "verified_functionality": "Quick/Standard/Deep ScanSession with pause/resume/cancel, two-stage size+SHA-256 duplicate finder, .cache/storage-cache.json & storage-history.json.",
        "missing_test_coverage": "Uncommitted scanner.ts cache fast-path returns empty children/categories; cache uses TTL Map rather than LRU eviction.",
    },
    {
        "module_id": "MOD-07",
        "module_name": "Application Intelligence & Deep Uninstaller",
        "main_directory": "server/applications",
        "layer_classification": "Backend / Windows Registry & AppX",
        "primary_responsibility": "4-source installed app discovery (HKLM/WOW64/HKCU/AppX), process PID correlation, 8-scope disk footprint, app comparison, 5-step uninstaller with .reg backup.",
        "dependencies": "child_process, fs, path, os, server/powershell-runner.ts, server/windows-bridge.ts, server/scanner.ts",
        "related_test_files": "scripts/test_apps_engine.ts; scripts/test_phase3_apps.ts",
        "related_documentation": "release/PHASE3-RELEASE-REPORT.md; reports/APPLICATION-INVENTORY-REPORT.md; reports/FOOTPRINT-ANALYSIS-REPORT.md; reports/UNINSTALL-REPORT.md; reports/LEFTOVER-CLEANUP-REPORT.md",
        "verified_functionality": "Multi-hive + AppX discovery, footprint & tree builder, comparison, uninstall plan & simulated leftover cleanup.",
        "missing_test_coverage": "Destructive executeOfficialUninstall & live registry key deletion are not executed in automated tests; uninstaller uses unencoded PowerShell execAsync.",
    },
    {
        "module_id": "MOD-08",
        "module_name": "System Utilities & Cleaners",
        "main_directory": "server/utilities",
        "layer_classification": "Backend / Windows Utilities",
        "primary_responsibility": "Large file finder, empty folder cleaner, temp file analyzer, folder comparator, batch rename, multi-hash checksums, startup manager, disk info/benchmark, Recycle Bin COM, dev cleaner.",
        "dependencies": "fs, path, os, crypto, perf_hooks, server/powershell-runner.ts, server/windows-bridge.ts, server/scanner.ts",
        "related_test_files": "scripts/test_phase4_utilities.ts; scripts/test_phase5_system.ts; scripts/test_apps_engine.ts",
        "related_documentation": "release/PHASE4-RELEASE-REPORT.md; release/PHASE5-RELEASE-REPORT.md; reports/PERFORMANCE-REPORT.md",
        "verified_functionality": "All 10 utility classes implemented and wired to /api/utils/*, /api/recycle-bin/*, /api/dev-cleaner/*, /api/drives/benchmark.",
        "missing_test_coverage": "Startup toggle mutation, Recycle Bin restore/empty, and Temp clean mutations are not verified end-to-end in destructive mode.",
    },
    {
        "module_id": "MOD-09",
        "module_name": "Win32 Permissions & Global Settings",
        "main_directory": "server",
        "layer_classification": "Backend / Security & Preferences",
        "primary_responsibility": "PowerShell Get-Acl depth-4 ACL extraction, R/W/X token access probing, CSV/JSON ACL export, and persistent .cache/settings.json preferences.",
        "dependencies": "fs, path, os, server/powershell-runner.ts",
        "related_test_files": "scripts/test_phase5_system.ts; scripts/test_phase6_performance_security.ts",
        "related_documentation": "release/PHASE5-RELEASE-REPORT.md",
        "verified_functionality": "ACL owner/group/rules extraction, CSV/JSON export, settings load/update/merge/reset persisted to .cache/settings.json.",
        "missing_test_coverage": "Settings fields (e.g., maxConcurrentWorkers, cacheRetentionDays) are stored in JSON but not dynamically enforced across all engines.",
    },
    {
        "module_id": "MOD-10",
        "module_name": "Frontend Shell, API Client & Shared Utilities",
        "main_directory": "src",
        "layer_classification": "Frontend (React Root, API Client & Utilities)",
        "primary_responsibility": "React 19 root App state, multi-tab state, keyboard shortcuts, HTTP/SSE ApiService client, TypeScript domain types, category tokens, byte/date formatters, squarified treemap math.",
        "dependencies": "react, react-dom, clsx, tailwind-merge, lucide-react",
        "related_test_files": "None (no frontend unit/E2E tests)",
        "related_documentation": "reports/PROJECT-AUDIT.md; reports/DUPLICATE-REPORT.md; release/PROJECT-ARCHITECTURE-REPORT.md",
        "verified_functionality": "Complete TypeScript client against 127.0.0.1:3579, squarified treemap layout computation, One UI theme/category constants.",
        "missing_test_coverage": "100% of frontend modules lack automated unit, component, or UI integration tests.",
    },
    {
        "module_id": "MOD-11",
        "module_name": "Core Explorer & Preview UI",
        "main_directory": "src/components",
        "layer_classification": "Frontend (Explorer, Navigation, Preview & Transfers)",
        "primary_responsibility": "Frameless titlebar, collapsible sidebar, breadcrumb/search header, dashboard, virtualized list/grid views, dual-pane commander, live inspector, quick preview modal, properties modal, activity drawer, drives view.",
        "dependencies": "react, lucide-react, prismjs, src/services/api.ts, src/types/index.ts, window.electronAPI",
        "related_test_files": "None (no frontend unit/E2E tests)",
        "related_documentation": "reports/PROJECT-AUDIT.md; release/PHASE1-RELEASE-REPORT.md; reports/TESTING-REPORT.md",
        "verified_functionality": "7+ view modes, multi-tab bar, Spacebar quick look, image/video/audio/PDF/CSV/code inspector, context menus, rename/delete modals.",
        "missing_test_coverage": "No automated React component or Playwright/Electron UI verification; ActivityCenterDrawer lacks pause control claimed in README.",
    },
    {
        "module_id": "MOD-12",
        "module_name": "Storage, Applications, Utilities & System UI",
        "main_directory": "src/components",
        "layer_classification": "Frontend (Analytics, Apps, Utilities & Settings Views)",
        "primary_responsibility": "Interactive Storage X-Ray treemap, Duplicate Finder, Large Files view, Scan History timeline, Applications dashboard/details/compare/deep-uninstall, 9-tab System Utilities, ACL Permissions, Settings.",
        "dependencies": "react, lucide-react, src/services/api.ts, src/utils/treemap.ts, src/utils/categories.ts",
        "related_test_files": "None (no frontend unit/E2E tests)",
        "related_documentation": "release/PHASE2-RELEASE-REPORT.md..PHASE5-RELEASE-REPORT.md",
        "verified_functionality": "Full UI components wired to Storage, Apps, Utilities, Permissions, and Settings API endpoints.",
        "missing_test_coverage": "No automated UI tests; interactive SSE cancellation, deep uninstall dialogs, and utilities forms untested in headless/UI harness.",
    },
    {
        "module_id": "MOD-13",
        "module_name": "Automated QA Suites & Operational Scripts",
        "main_directory": "scripts",
        "layer_classification": "Testing & Operational Scripts",
        "primary_responsibility": "9 TypeScript backend/API QA test runners (run_qa_tests, test_apps_engine, test_scan_lifecycle, test_phase1..6), 5 PowerShell build/cert/launch/query scripts, 2 Windows release batch helpers.",
        "dependencies": "tsx, node http/fs/crypto, dist-server/index.cjs, server/*.ts, PowerShell System.Drawing & PKI",
        "related_test_files": "Self (contains all test suites)",
        "related_documentation": "README.md; reports/TESTING-REPORT.md; release/PHASE1-RELEASE-REPORT.md..PHASE6-RELEASE-REPORT.md",
        "verified_functionality": "Custom TypeScript test harnesses using fetch against 127.0.0.1:3579 and direct engine imports.",
        "missing_test_coverage": "No npm test script in package.json; tests rely on pre-built dist-server/index.cjs; CI does not execute any tests.",
    },
    {
        "module_id": "MOD-14",
        "module_name": "CI/CD, Build & Release Packaging",
        "main_directory": ".",
        "layer_classification": "Build, CI/CD & Release Configuration",
        "primary_responsibility": "Vite React bundling, esbuild CJS server bundling, electron-builder NSIS/portable/dir Windows x64 packaging, TypeScript config, Tailwind CSS v4 Vite setup, GitHub Actions CI & tag release workflows.",
        "dependencies": "vite, esbuild, electron-builder, typescript, @tailwindcss/vite, GitHub Actions",
        "related_test_files": "None (CI runs npm run build:all only)",
        "related_documentation": "release/BUILD-REPORT.md; release/FINAL-BUILD-REPORT.md; reports/CLEANUP-REPORT.md",
        "verified_functionality": "Reproducible Vite + esbuild + electron-builder targets (dir, portable, nsis) and GitHub Actions CI/release YAML definitions.",
        "missing_test_coverage": "CI workflow runs build only (no typecheck tsc --noEmit, no backend QA suites); electron-builder.json contains hardcoded test PFX password.",
    },
]


DOC_METADATA = {
    "README.md": ("Main README", "Windows File Explorer & Storage Intelligence overview, features, shortcuts, build & QA commands", "ALL", "Partially Verified / Minor Overclaim", "Claims transfer pause/cancel (only cancel exists in TransferManager/ActivityCenterDrawer); omits 3 additional scripts outside test_phase1..6."),
    "LICENSE": ("License", "MIT License notice (Copyright (c) 2026 Jack026)", "ALL", "Verified", "Consistent with package.json license field."),
    "resources/icons/README.txt": ("Asset Documentation", "Icon pack contents and Tauri/Windows ICO usage notes", "MOD-01, MOD-14", "Unverified Asset Provenance", "Mentions tauri/ subdirectory despite Electron runtime; no author or license metadata (UR-01)."),
    "release/FEATURE-COMPLETION-MATRIX.md": ("Feature Matrix", "34-module completion matrix mapping UI, backend, and phase test suites", "ALL", "Partially Inaccurate Claims", "Row 12 claims SQLite/JSON (only JSON exists); Row 10 claims LRU cache (TTL Map only); Row 6 claims chunked transfer manager."),
    "release/KNOWN-LIMITATIONS.md": ("Scope & Limitations", "OS elevation, network/symlink, uninstaller silent flags, WMI SMART fallback, roadmap", "MOD-04, MOD-07, MOD-08, MOD-09", "Partially Outdated", "Lists Multi-Tabbed Explorer Windows in Future Roadmap while TabBar.tsx already implements multi-tab browsing in one window."),
    "release/PROJECT-ARCHITECTURE-REPORT.md": ("Architecture Report", "Decoupled Electron + Express 127.0.0.1:3579 + Win32/PowerShell/COM architecture", "MOD-01..MOD-12", "Partially Inaccurate Claims", "Repeats LRU cache claim (TTL Map only); omits unencoded PowerShell calls in uninstaller.ts."),
    "release/BUILD-REPORT.md": ("Build & Release Report", "Nov 13 portable executable build spec (112,655,001 bytes), SHA-256, 14-test QA summary", "MOD-13, MOD-14", "Historical / Superseded", "Reports earlier Nov 13 portable EXE size (107.4 MB) vs current Nov 14 binary (113.6 MB) and omits Setup.exe added later."),
    "release/FINAL-BUILD-REPORT.md": ("Build & Release Report", "Nov 13 build summary (108.31 MB EXE, 10-test apps suite, feature matrix)", "MOD-07, MOD-08, MOD-14", "Historical / Inaccurate Detail", "Cites SHFileOperationW whereas windows-bridge.ts uses VisualBasic FileIO COM; binary size differs from current Setup/Portable builds."),
    "release/PHASE1-RELEASE-REPORT.md": ("Phase Release Report", "Phase 1 capabilities (tabs, 7 views, drives, deep search, properties, preview, transfers, undo/redo)", "MOD-03, MOD-10, MOD-11", "Partially Inaccurate", "Contains Ultimate Master Prompt V2 reference; claims transfer speeds displayed in drawer (ActivityCenterDrawer omits speed display)."),
    "release/PHASE2-RELEASE-REPORT.md": ("Phase Release Report", "Phase 2 storage X-Ray treemap, SSE pause/resume/cancel, cache, large files, scan history", "MOD-06, MOD-12", "Requires Phase 5 Re-Verification", "Reports historical 39/39 pass results; later uncommitted edits modified scanner.ts and scan-manager.ts."),
    "release/PHASE3-RELEASE-REPORT.md": ("Phase Release Report", "Phase 3 AppDiscovery, AppFootprintAnalyzer, Comparator, export, AppUninstaller", "MOD-07, MOD-12", "Requires Phase 5 Re-Verification", "Reports historical 49/49 pass results and Nov 13 binary metadata."),
    "release/PHASE4-RELEASE-REPORT.md": ("Phase Release Report", "Phase 4 Recycle Bin COM, Dev Cleaner, Duplicates, Temp, Empty Folders, Checksums, Startup, Disks", "MOD-06, MOD-08, MOD-12", "Requires Phase 5 Re-Verification", "Reports historical 49/49 pass results; includes local filesystem path in launch verification snippet."),
    "release/PHASE5-RELEASE-REPORT.md": ("Phase Release Report", "Phase 5 Get-Acl Permissions, Multi-hive Startup Manager, Drive Benchmark, Global Settings", "MOD-08, MOD-09, MOD-12", "Requires Phase 5 Re-Verification", "Reports historical 49/49 pass results; disk benchmark throughput reflects cached OS reads of kernel32.dll."),
    "release/PHASE6-RELEASE-REPORT.md": ("Phase Release Report", "Phase 6 security audit, benchmarks, 59/59 test summary, NSIS/portable/dir deliverables", "MOD-05, MOD-13, MOD-14", "Partially Inaccurate Claims", "Claims all PowerShell calls use -EncodedCommand (uninstaller.ts uses plain execAsync PowerShell); tests require re-execution in Phase 5."),
    "release/PERFORMANCE-REPORT.md": ("Benchmark Report", "Phase 6 SLA benchmark metrics (9.18ms paint, 206.5 MB/s SHA-256, 4030 MB/s read, 14.2 MB heap)", "MOD-06, MOD-08, MOD-13", "Requires Phase 8 Audit", "Duplicate title/role with reports/PERFORMANCE-REPORT.md; sequential read reads cached kernel32.dll repeatedly."),
    "release/SECURITY-AUDIT-REPORT.md": ("Security Record", "Evaluation of protected paths, -EncodedCommand, null-byte check, 127.0.0.1 bind, Recycle Bin routing", "MOD-04, MOD-05, MOD-13", "Partially Overstated Claims", "Claims 0 vulnerabilities and all PowerShell calls use -EncodedCommand; misses unencoded calls in uninstaller.ts, uncalled validateAndSanitizePath in routes, and hardcoded PFX password."),
    "reports/APPLICATION-INVENTORY-REPORT.md": ("Engineering Report", "Multi-source app discovery architecture (HKLM, WOW64, HKCU, AppX) and PID matching", "MOD-07", "Verified Architecture / Unverified Live Counts", "Live machine count (293 apps, 40 running) is host/date-specific."),
    "reports/CLEANUP-REPORT.md": ("Engineering Report", "Tailwind v4 migration, esbuild server bundle, Electron lifecycle cleanup", "MOD-01, MOD-02, MOD-14", "Partially Outdated / PII Path", "Contains hardcoded local workstation path (needs Phase 10 redaction); states legacy config cleaned while tailwind.config.js remains; cites electron-builder 26.7.0 vs 26.18.0 locked."),
    "reports/DUPLICATE-REPORT.md": ("Engineering Report", "Code deduplication audit and 2-stage size + SHA-256 duplicate detection pipeline", "MOD-06, MOD-10", "Verified Architecture", "Benchmark timings (6.9-10.5ms) are historical from Nov 13 run."),
    "reports/FOOTPRINT-ANALYSIS-REPORT.md": ("Engineering Report", "8-scope application storage measurement and empirical registry vs on-disk comparison", "MOD-07", "Unverified Empirical Examples", "Table examples (VoiceStudio, Docker Desktop, Android Studio, 7-Zip) lack raw benchmark logs or reproducible script links."),
    "reports/LEFTOVER-CLEANUP-REPORT.md": ("Engineering Report", "Categories A-F leftover taxonomy, heuristic scoring, and Recycle Bin isolation", "MOD-07", "Inaccurate Implementation Detail", "Documents numeric score formula (+0.40/-0.80) & SHFileOperationW, whereas uninstaller.ts uses deterministic regex path rules and VisualBasic FileIO COM."),
    "reports/PERFORMANCE-REPORT.md": ("Benchmark Report", "Host timing metrics across Core FS, App Discovery (293 apps), Utilities, and CPU/RAM profile", "MOD-03, MOD-06, MOD-07, MOD-08", "Duplicate / Unverified Methodology", "Overlaps with release/PERFORMANCE-REPORT.md with different sample runs; CPU/RAM idle/peak lack captured profiler script."),
    "reports/PROJECT-AUDIT.md": ("Architecture Audit Report", "Phase 1 codebase component inventory and enhancement backlog for Phases 2-10", "MOD-01..MOD-11", "Historical Baseline", "Predates Phase 2-6 implementations; lists rust/cargo absence as reason Electron was kept."),
    "reports/SAFETY-TEST-REPORT.md": ("Security / Safety Record", "Protected paths, shared runtime uninstall guard, and ST-01..ST-06 safety matrix", "MOD-05, MOD-07", "Unbacked Test IDs", "Lists ST-01..ST-06 safety tests with no matching automated ST-01..ST-06 script in scripts/; lists paths beyond server/security.ts (handled via regex in uninstaller.ts)."),
    "reports/TESTING-REPORT.md": ("Test Report", "14-test QA matrix (10 in run_qa_tests.ts + 4 in test_scan_lifecycle.ts) and One UI compliance", "MOD-03, MOD-06, MOD-13", "Historical Test Record", "Historical Nov 13 run; requires fresh execution in Phase 5."),
    "reports/UNINSTALL-REPORT.md": ("Engineering Report", "5-step deep application uninstallation workflow and registry backup", "MOD-07", "Minor Inaccurate Detail", "Cites SHFileOperationW in Step 4 while code uses VisualBasic FileIO COM via PowerShell."),
}


TEST_METADATA = {
    "scripts/run_qa_tests.ts": ("Custom TS Fetch Harness (tsx)", "Integration QA Suite", "Drives, Directory listing, FileOps (create/rename/copy/move), Recycle Bin COM, Duplicates, Storage X-Ray, Cache", "Imports ../dist-server/index.cjs; calls http://127.0.0.1:3579/api", "Yes (requires dist-server/index.cjs built)", "MOD-02, MOD-03, MOD-04, MOD-06", "Historical summary in reports/TESTING-REPORT.md & release/BUILD-REPORT.md (no saved raw log file)"),
    "scripts/test_apps_engine.ts": ("Custom TS Harness (tsx)", "Applications & Utilities Engine Suite", "AppDiscovery, AppFootprintAnalyzer, AppUninstaller plan, LargeFileFinder, TempFileAnalyzer, Checksum, Startup, Disks", "Direct TypeScript module imports (no HTTP server)", "Yes (Windows host Registry/AppX/WMI)", "MOD-07, MOD-08", "Historical summary in release/FINAL-BUILD-REPORT.md & PHASE2-RELEASE-REPORT.md (no raw log file)"),
    "scripts/test_phase1_core.ts": ("Custom TS Fetch Harness (tsx)", "Phase 1 Core Explorer Suite", "Path autocomplete, deep search, file properties/hashes, Win32 ReadOnly attribute, duplicate/create/undo/redo, transfers", "Imports ../dist-server/index.cjs; calls http://127.0.0.1:3579/api", "Yes (requires dist-server/index.cjs built)", "MOD-02, MOD-03, MOD-04", "Historical summary in release/PHASE1-RELEASE-REPORT.md..PHASE6 (no raw log file)"),
    "scripts/test_phase2_storage.ts": ("Custom TS Fetch Harness (tsx)", "Phase 2 Storage Intelligence Suite", "Storage X-Ray, SSE scan lifecycle (start/pause/resume/cancel), folder sizing stream, cache stats, large files, scan history & delta", "Imports ../dist-server/index.cjs; calls http://127.0.0.1:3579/api", "Yes (requires dist-server/index.cjs built)", "MOD-02, MOD-06, MOD-08", "Historical summary in release/PHASE2-RELEASE-REPORT.md..PHASE6 (no raw log file)"),
    "scripts/test_phase3_apps.ts": ("Custom TS Fetch Harness (tsx)", "Phase 3 Applications Suite", "Registry/AppX app discovery, multi-source types, footprint, tree, largest files, compare, CSV/JSON export, uninstall plan & sim clean", "Imports ../dist-server/index.cjs; calls http://127.0.0.1:3579/api", "Yes (requires dist-server/index.cjs built)", "MOD-02, MOD-07", "Historical summary in release/PHASE3-RELEASE-REPORT.md..PHASE6 (no raw log file)"),
    "scripts/test_phase4_utilities.ts": ("Custom TS Fetch Harness (tsx)", "Phase 4 Utilities & Cleaners Suite", "Recycle Bin COM, Dev Cleaner (.git exclusion + trash), SHA-256 duplicates, empty folders, temp scan, checksums, startup, disks, folder compare", "Imports ../dist-server/index.cjs; calls http://127.0.0.1:3579/api", "Yes (requires dist-server/index.cjs built)", "MOD-02, MOD-04, MOD-06, MOD-08", "Historical summary in release/PHASE4-RELEASE-REPORT.md..PHASE6 (no raw log file)"),
    "scripts/test_phase5_system.ts": ("Custom TS Fetch Harness (tsx)", "Phase 5 System, ACL & Settings Suite", "Win32 Get-Acl on C:\\Windows & user home, ACL CSV/JSON export, startup manager & export, disk info & sequential read benchmark, settings persistence/reset", "Imports ../dist-server/index.cjs; calls http://127.0.0.1:3579/api", "Yes (requires dist-server/index.cjs built)", "MOD-02, MOD-08, MOD-09", "Historical summary in release/PHASE5-RELEASE-REPORT.md..PHASE6 (no raw log file)"),
    "scripts/test_phase6_performance_security.ts": ("Custom TS Hybrid Harness (tsx)", "Phase 6 Security & Performance Suite", "Null-byte/path sanitization, protected Windows paths, PowerShell command injection immunity, 127.0.0.1 binding, latency/throughput/heap benchmarks", "Imports ../server/*.ts directly AND ../dist-server/index.cjs", "Yes (requires dist-server/index.cjs built)", "MOD-02, MOD-04, MOD-05, MOD-08, MOD-09", "Historical summary in release/PHASE6-RELEASE-REPORT.md, SECURITY-AUDIT-REPORT.md & PERFORMANCE-REPORT.md"),
    "scripts/test_scan_lifecycle.ts": ("Custom TS Script (tsx)", "ScanManager Lifecycle Check", "Quick scan, Standard scan, Pause/Resume, Cancel on temporary fixture", "Direct TypeScript import of ../server/scan-manager", "Yes (runs standalone via tsx)", "MOD-06", "Summarized in reports/TESTING-REPORT.md (tests 11-14)"),
}


CONFIG_METADATA = {
    "package.json": ("NPM Package Manifest", "Project root / runtime & scripts", "name=smart-explorer, version=1.0.0, author=Jack026, license=MIT, 8 runtime deps, 15 devDeps, 7 npm scripts (no test script)", "Missing repository/homepage/bugs fields (UR-05); electron-builder range ^26.7.0 vs 26.18.0 locked."),
    "package-lock.json": ("NPM Lockfile (v3)", "Dependency pinning", "503 locked package entries (76 runtime, 427 dev/build); 0 missing license entries", "Includes optional cross-platform native binaries; dev-only WTFPL/MPL-2.0 transitive deps."),
    "tsconfig.json": ("TypeScript Compiler Config", "Frontend only (include: [src])", "target=ES2022, module=ESNext, moduleResolution=bundler, jsx=react-jsx, noEmit=true, strict=false", "Does not typecheck server/ or scripts/; strict mode disabled."),
    "vite.config.ts": ("Vite Bundler Config", "Frontend dev/build", "Plugins: react(), tailwindcss(); base=./; dev server port 5173 proxying /api to 127.0.0.1:3579", "Configured for Electron file:// relative asset resolution."),
    "tailwind.config.js": ("Tailwind CSS Config (Legacy v3 style)", "Frontend styling", "DarkMode class, custom obsidian & category color palettes, Inter/JetBrains Mono fonts", "Potentially obsolete/unused alongside @tailwindcss/vite v4 (@import tailwindcss in src/index.css)."),
    ".gitignore": ("Git Ignore Rules", "Repository VCS hygiene", "Ignores node_modules/, dist/, dist-electron/, dist-server/, .cache/, release/*.exe, release/Windows-File-Explorer-win-x64/, build/*.pfx", "Untracked tatus --short and src/index.d.ts are not ignored."),
    "electron-builder.json": ("Electron Packager Config", "Windows x64 distribution", "appId=com.windowsexplorer.desktop, output=dist-electron, targets=[dir, portable, nsis] x64, publisherName=Jack026", "Contains hardcoded self-signed PFX password in signtoolOptions (UR-06); value redacted."),
    ".github/workflows/ci.yml": ("GitHub Actions CI Workflow", "CI on push/PR to main", "Runs on windows-latest, Node 20, npm ci, npm run build:all", "No automated test execution or tsc --noEmit verification."),
    ".github/workflows/release.yml": ("GitHub Actions Release Workflow", "Tag-triggered Windows Release (v*.*.*)", "Runs on windows-latest, Node 20, npm ci, npm run build:release, softprops/action-gh-release@v2", "Publishes dist-electron/*.exe, *.yml, *.blockmap; local certificate.pfx is gitignored so CI signing will fail or skip unless secret provided."),
    "build/certificate.cer": ("Public X.509 Code-Signing Cert", "Code-signing trust distribution", "Self-signed certificate CN=Jack026, O=Windows File Explorer, C=US (valid 2026-11-14 to 2031-11-14)", "Public cert only; paired private PFX (build/certificate.pfx) is excluded."),
    "release/certificate.cer": ("Public X.509 Code-Signing Cert (Copy)", "Release distribution bundle", "Identical public cert copy alongside Install-Certificate.bat", "Public cert only."),
    "build/certificate.pfx": ("Private Code-Signing PFX Keypair", "Local signing key (EXCLUDED)", "PKCS#12 private keypair for self-signed test signing", "SENSITIVE PRIVATE KEY: gitignored and strictly excluded from dataset."),
    ".cache/settings.json": ("Runtime Settings Cache", "Local runtime state (EXCLUDED)", "Persisted local user settings JSON created during local runtime/tests", "Gitignored local runtime artifact; excluded from dataset."),
}


def extract_markdown_title(file_path: Path) -> str:
    try:
        with file_path.open("r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                s = line.strip()
                if s.startswith("# "):
                    return s[2:].strip()
    except OSError:
        pass
    return file_path.name


def count_run_tests(file_path: Path) -> int:
    try:
        text = file_path.read_text(encoding="utf-8", errors="replace")
        if file_path.name == "test_scan_lifecycle.ts":
            return 4  # Quick scan, Standard scan, Pause/Resume, Cancel steps in main()
        return len(re.findall(r"\bawait\s+runTest\s*\(", text))
    except OSError:
        return 0


def write_csv(path: Path, headers: List[str], rows: List[List[object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        writer.writerows(rows)


def main() -> None:
    repo_root = Path(".").resolve()
    out_dir = repo_root / "PRE_SUBMISSION" / "02_INVENTORY"
    out_dir.mkdir(parents=True, exist_ok=True)

    scan = inventory.scan_repository(repo_root)
    records = scan["non_node_modules_records"]
    nm = scan["node_modules"]
    tracked_entries = scan["tracked_entries"]
    status_map = scan["status_map"]

    # 1. source-files.csv
    sf_headers = [
        "relative_path",
        "filename",
        "extension",
        "size_bytes",
        "line_count",
        "file_category",
        "directory",
        "git_status",
        "is_git_tracked",
        "source_classification",
        "dataset_inclusion",
        "exclusion_reason",
        "module_id",
    ]
    sf_rows = [
        [
            r["relative_path"],
            r["filename"],
            r["extension"],
            r["size_bytes"],
            "" if r["line_count"] is None else r["line_count"],
            r["file_category"],
            r["directory"],
            r["git_status"],
            "true" if r["is_git_tracked"] else "false",
            r["source_classification"],
            r["dataset_inclusion"],
            r["exclusion_reason"],
            r["module_id"],
        ]
        for r in records
    ]
    write_csv(out_dir / "source-files.csv", sf_headers, sf_rows)

    # 2. modules-inventory.csv
    by_mod: Dict[str, List[Dict]] = {}
    for r in records:
        by_mod.setdefault(r["module_id"], []).append(r)

    mod_headers = [
        "module_id",
        "module_name",
        "main_directory",
        "layer_classification",
        "important_source_files",
        "file_count",
        "total_size_bytes",
        "total_lines",
        "primary_responsibility",
        "dependencies",
        "related_test_files",
        "related_documentation",
        "verified_functionality",
        "missing_test_coverage",
    ]
    mod_rows = []
    for m in MODULE_DEFINITIONS:
        m_recs = [
            r
            for r in by_mod.get(m["module_id"], [])
            if r["source_classification"] in {"original_source", "original_artifact"}
        ]
        files_list = "; ".join(r["relative_path"] for r in m_recs)
        total_sz = sum(r["size_bytes"] for r in m_recs)
        total_ln = sum(r["line_count"] or 0 for r in m_recs)
        mod_rows.append(
            [
                m["module_id"],
                m["module_name"],
                m["main_directory"],
                m["layer_classification"],
                files_list,
                len(m_recs),
                total_sz,
                total_ln,
                m["primary_responsibility"],
                m["dependencies"],
                m["related_test_files"],
                m["related_documentation"],
                m["verified_functionality"],
                m["missing_test_coverage"],
            ]
        )
    write_csv(out_dir / "modules-inventory.csv", mod_headers, mod_rows)

    # 3. documentation-inventory.csv
    doc_recs = [
        r
        for r in records
        if r["file_category"]
        in {
            inventory.CAT_DOCUMENTATION,
            inventory.CAT_ENGINEERING_REPORTS,
            inventory.CAT_BENCHMARK_DATA,
            inventory.CAT_SECURITY_RECORDS,
        }
    ]
    doc_headers = [
        "relative_path",
        "title",
        "document_type",
        "line_count",
        "size_bytes",
        "subject",
        "related_modules",
        "verification_status",
        "issues_or_conflicts",
    ]
    doc_rows = []
    for r in doc_recs:
        rel = r["relative_path"]
        fp = repo_root / rel
        title = extract_markdown_title(fp) if rel.endswith(".md") else rel
        meta = DOC_METADATA.get(
            rel,
            ("Documentation", "Unclassified document", "UNMAPPED", "Unverified", "Requires manual review"),
        )
        doc_rows.append(
            [
                rel,
                title,
                meta[0],
                r["line_count"] or "",
                r["size_bytes"],
                meta[1],
                meta[2],
                meta[3],
                meta[4],
            ]
        )
    write_csv(out_dir / "documentation-inventory.csv", doc_headers, doc_rows)

    # 4. test-files-inventory.csv
    test_recs = [r for r in records if r["file_category"] == inventory.CAT_TEST_SOURCE]
    test_headers = [
        "test_file_path",
        "testing_framework",
        "test_suite_or_phase",
        "test_case_count",
        "line_count",
        "size_bytes",
        "subject_being_tested",
        "execution_mode",
        "appears_executable",
        "related_source_modules",
        "existing_result_evidence",
    ]
    test_rows = []
    for r in test_recs:
        rel = r["relative_path"]
        meta = TEST_METADATA[rel]
        tc_count = count_run_tests(repo_root / rel)
        test_rows.append(
            [
                rel,
                meta[0],
                meta[1],
                tc_count,
                r["line_count"] or 0,
                r["size_bytes"],
                meta[2],
                meta[3],
                meta[4],
                meta[5],
                meta[6],
            ]
        )
    write_csv(out_dir / "test-files-inventory.csv", test_headers, test_rows)

    # 5. configuration-inventory.csv
    cfg_recs = [
        r
        for r in records
        if r["relative_path"] in CONFIG_METADATA
    ]
    cfg_headers = [
        "relative_path",
        "config_type",
        "scope",
        "size_bytes",
        "git_tracked",
        "key_settings_summary",
        "security_or_sync_notes",
    ]
    cfg_rows = []
    for r in cfg_recs:
        rel = r["relative_path"]
        meta = CONFIG_METADATA[rel]
        cfg_rows.append(
            [
                rel,
                meta[0],
                meta[1],
                r["size_bytes"],
                "true" if r["is_git_tracked"] else "false",
                meta[2],
                meta[3],
            ]
        )
    write_csv(out_dir / "configuration-inventory.csv", cfg_headers, cfg_rows)

    # 6. git-tracked-files.csv
    rec_by_path = {r["relative_path"]: r for r in records}
    git_headers = [
        "relative_path",
        "mode",
        "blob_sha",
        "stage",
        "size_bytes",
        "extension",
        "file_category",
        "working_tree_status",
        "module_id",
    ]
    git_rows = []
    for rel_path in sorted(tracked_entries, key=str.lower):
        te = tracked_entries[rel_path]
        r = rec_by_path.get(rel_path)
        git_rows.append(
            [
                rel_path,
                te["mode"],
                te["blob_sha"],
                te["stage"],
                r["size_bytes"] if r else "",
                r["extension"] if r else "",
                r["file_category"] if r else "",
                status_map.get(rel_path, "clean"),
                r["module_id"] if r else "",
            ]
        )
    write_csv(out_dir / "git-tracked-files.csv", git_headers, git_rows)

    # 7. excluded-files.csv
    exc_headers = [
        "relative_path_or_scope",
        "exclusion_type",
        "file_count",
        "size_bytes",
        "git_tracked",
        "reason_for_exclusion",
    ]
    exc_rows = []
    for r in records:
        if r["dataset_inclusion"] == "exclude":
            exc_rows.append(
                [
                    r["relative_path"],
                    r["file_category"],
                    1,
                    r["size_bytes"],
                    "true" if r["is_git_tracked"] else "false",
                    r["exclusion_reason"],
                ]
            )
    # Add node_modules per-top-level-package rows (accounts for all 17,409 third-party files cleanly)
    for pkg_dir in sorted(nm["packages_breakdown"]):
        info = nm["packages_breakdown"][pkg_dir]
        exc_rows.append(
            [
                f"node_modules/{pkg_dir}",
                inventory.CAT_THIRD_PARTY,
                info["files"],
                info["bytes"],
                "false",
                "Third-party npm package directory (excluded from original source code; tracked via package-lock.json).",
            ]
        )
    write_csv(out_dir / "excluded-files.csv", exc_headers, exc_rows)

    # 8. dataset-eligibility-matrix.csv
    src_code_cnt = sum(1 for r in records if r["file_category"] == inventory.CAT_ORIGINAL_SOURCE)
    test_cnt = sum(1 for r in records if r["file_category"] == inventory.CAT_TEST_SOURCE)
    total_test_cases = sum(count_run_tests(repo_root / r["relative_path"]) for r in test_recs)
    elig_headers = [
        "Artifact",
        "Available",
        "Verified",
        "Estimated count",
        "Evidence path",
        "Potential use",
    ]
    elig_rows = [
        [
            "Source code with history",
            "Yes (Partial History)",
            "Yes (Tree & Files Audited; History Squashed)",
            src_code_cnt,
            "src/, server/, electron/, index.html; Git refs main & github-main-history",
            "Primary codebase for code comprehension, architecture mapping, and refactoring/enhancement tasks (note: squashed initial commit limits pre-release commit granularity).",
        ],
        [
            "Defect tickets with fixes",
            "Partial (Commit Fix Records & Uncommitted Refactor Only)",
            "Pending Phase 3/4 Verification",
            0,
            "git log (7659e406, 232e3592); uncommitted git diff; reports/CLEANUP-REPORT.md (historical bug narratives only)",
            "No exported GitHub issue tracker JSON exists locally; Phase 4 will verify genuine commit-backed fixes and retrospective defect records.",
        ],
        [
            "Test campaigns and reports",
            "Yes (Requires Re-Execution in Phase 5)",
            "Partial (Files & Historical Reports Verified; Execution Pending Phase 5)",
            f"{test_cnt} scripts ({total_test_cases} test definitions) + 7 reports",
            "scripts/test_*.ts, scripts/run_qa_tests.ts, reports/TESTING-REPORT.md, release/PHASE1..6-RELEASE-REPORT.md",
            "Automated API/OS integration QA suites and historical verification matrices once re-executed on live Windows host in Phase 5.",
        ],
        [
            "Design documents and specifications",
            "Yes",
            "Partial (Cross-Checked Against Code; Discrepancies Noted)",
            len(doc_recs),
            "README.md, release/PROJECT-ARCHITECTURE-REPORT.md, release/FEATURE-COMPLETION-MATRIX.md, reports/*.md",
            "Architecture diagrams, feature matrices, leftover heuristics, and requirements-to-implementation gap benchmarks.",
        ],
        [
            "Requirements traced to code",
            "Partial (Phase Matrix & Audit Backlog)",
            "Partial (Verified Against Code with Known Drift)",
            14,
            "release/FEATURE-COMPLETION-MATRIX.md (34 rows); reports/PROJECT-AUDIT.md (7 backlog items); 14 logical modules",
            "Traceability between documented capabilities/SLAs and actual TypeScript modules.",
        ],
        [
            "Code reviews",
            "Minimal (Copilot PR Plan/Fix Branch Only)",
            "Yes (Inspected in Git)",
            1,
            "origin/copilot/fix-release-job-failure (60775fd6, 232e3592)",
            "No local GitHub PR review comment export exists; only 1 Copilot agent fix branch exists in Git.",
        ],
        [
            "Diagnostic definitions",
            "Yes (Security, ACL, Disk & App Leftover Rules)",
            "Partial (Pending Phase 5/7/8 Verification)",
            4,
            "server/security.ts, server/permissions-engine.ts, server/applications/uninstaller.ts, release/PERFORMANCE-REPORT.md",
            "Windows diagnostic schemas, ACL analysis structures, benchmark definitions, and leftover safety taxonomy.",
        ],
        [
            "Firmware and drivers",
            "No",
            "Yes (Verified Absent)",
            0,
            "N/A (User-mode Electron + Node.js desktop app; WMI queries only)",
            "Not applicable — no kernel drivers, INF files, or firmware source exist in this repository.",
        ],
    ]
    write_csv(out_dir / "dataset-eligibility-matrix.csv", elig_headers, elig_rows)

    # 9. Compute detailed statistics JSON
    cat_counts: Dict[str, Dict[str, int]] = {}
    for r in records:
        c = r["file_category"]
        entry = cat_counts.setdefault(c, {"files": 0, "bytes": 0, "lines": 0})
        entry["files"] += 1
        entry["bytes"] += r["size_bytes"]
        entry["lines"] += r["line_count"] or 0

    cat_counts[inventory.CAT_THIRD_PARTY] = {
        "files": nm["files"],
        "bytes": nm["bytes"],
        "lines": 0,
    }

    ext_counts: Dict[str, Dict[str, int]] = {}
    for r in records:
        e = r["extension"]
        entry = ext_counts.setdefault(e, {"files": 0, "bytes": 0})
        entry["files"] += 1
        entry["bytes"] += r["size_bytes"]

    inc_records = [r for r in records if r["dataset_inclusion"] == "include"]
    rev_records = [r for r in records if r["dataset_inclusion"] == "review_required"]
    exc_records = [r for r in records if r["dataset_inclusion"] == "exclude"]

    def count_orig_ext(exts: set) -> int:
        return sum(
            1
            for r in records
            if r["source_classification"] in {"original_source", "original_artifact"}
            and r["extension"] in exts
        )

    orig_code_records = [
        r
        for r in records
        if r["file_category"] in {inventory.CAT_ORIGINAL_SOURCE, inventory.CAT_TEST_SOURCE, inventory.CAT_SCRIPTS}
    ]
    frontend_files = [r for r in records if r["relative_path"].startswith("src/") or r["relative_path"] == "index.html"]
    backend_files = [r for r in records if r["relative_path"].startswith("server/")]
    electron_code_files = [r for r in records if r["relative_path"] in {"electron/main.cjs", "electron/preload.cjs"}]
    windows_integration_files = [
        r
        for r in records
        if r["relative_path"]
        in {
            "server/windows-bridge.ts",
            "server/powershell-runner.ts",
            "server/permissions-engine.ts",
            "server/security.ts",
            "server/applications/discovery.ts",
            "server/applications/footprint.ts",
            "server/applications/uninstaller.ts",
            "server/utilities/index.ts",
            "server/explorer-engine.ts",
        }
        or r["extension"] in {".ps1", ".bat"}
    ]

    stats = {
        "generated_at_utc": scan["generated_at_utc"],
        "repository": {
            "name": "Windows File Explorer & Storage Intelligence Platform (smart-explorer)",
            "github_url": "https://github.com/Jack026/Windows-File-Explorer",
            "active_branch": "main",
        },
        "summary_counts": {
            "total_repository_files_excl_git_and_presubmission": len(records) + nm["files"],
            "total_non_node_modules_files": len(records),
            "total_directories_excl_git_and_presubmission": scan["total_directories_excl_git_and_presubmission"],
            "total_git_tracked_files": len(tracked_entries),
            "total_untracked_files_excl_node_modules_and_presubmission": sum(1 for r in records if not r["is_git_tracked"]),
            "total_untracked_files_incl_node_modules_excl_presubmission": sum(1 for r in records if not r["is_git_tracked"]) + nm["files"],
            "modified_tracked_files_in_working_tree": sum(1 for r in records if r["git_status"] == "tracked_modified"),
            "total_application_source_files_cat1": sum(1 for r in records if r["file_category"] == inventory.CAT_ORIGINAL_SOURCE),
            "total_test_source_files_cat2": test_cnt,
            "total_operational_scripts_cat3": sum(1 for r in records if r["file_category"] == inventory.CAT_SCRIPTS),
            "total_original_code_and_script_files_cat1_2_3": len(orig_code_records),
            "total_logical_modules": len(MODULE_DEFINITIONS),
            "frontend_source_files": len(frontend_files),
            "backend_source_files": len(backend_files),
            "electron_code_files": len(electron_code_files),
            "windows_integration_files": len(windows_integration_files),
            "total_typescript_files": count_orig_ext({".ts", ".tsx", ".d.ts"}),
            "total_javascript_files": count_orig_ext({".js", ".cjs", ".mjs"}),
            "total_python_files_original_repo": count_orig_ext({".py"}),
            "total_powershell_scripts": count_orig_ext({".ps1"}),
            "total_batch_scripts": count_orig_ext({".bat"}),
            "total_test_cases_defined_across_9_scripts": total_test_cases,
            "total_markdown_files": sum(1 for r in records if r["extension"] == ".md"),
            "total_json_files_excl_node_modules": sum(1 for r in records if r["extension"] == ".json"),
            "total_json_files_source_config": sum(
                1
                for r in records
                if r["extension"] == ".json" and r["source_classification"] != "generated"
            ),
            "total_configuration_files_cat4": sum(1 for r in records if r["file_category"] == inventory.CAT_CONFIGURATION),
            "total_build_release_config_files_cat9": sum(1 for r in records if r["file_category"] == inventory.CAT_BUILD_RELEASE_CONFIG),
            "total_documentation_files_cat5": sum(1 for r in records if r["file_category"] == inventory.CAT_DOCUMENTATION),
            "total_engineering_reports_cat6": sum(1 for r in records if r["file_category"] == inventory.CAT_ENGINEERING_REPORTS),
            "total_benchmark_report_files_cat7": sum(1 for r in records if r["file_category"] == inventory.CAT_BENCHMARK_DATA),
            "total_security_record_files_cat8": sum(1 for r in records if r["file_category"] == inventory.CAT_SECURITY_RECORDS),
            "total_third_party_node_modules_files_cat10": nm["files"],
            "total_generated_files_cat11": sum(1 for r in records if r["file_category"] == inventory.CAT_GENERATED),
        },
        "size_metrics_bytes": {
            "total_repository_size_excl_git_and_presubmission": sum(r["size_bytes"] for r in records) + nm["bytes"],
            "non_node_modules_size": sum(r["size_bytes"] for r in records),
            "original_application_source_size_cat1": sum(
                r["size_bytes"] for r in records if r["file_category"] == inventory.CAT_ORIGINAL_SOURCE
            ),
            "original_code_test_script_size_cat1_2_3": sum(r["size_bytes"] for r in orig_code_records),
            "node_modules_size": nm["bytes"],
            "generated_build_and_release_binaries_size": sum(
                r["size_bytes"] for r in records if r["file_category"] == inventory.CAT_GENERATED
            ),
            "git_internals_size": scan["git_internals"]["bytes"],
            "git_internals_file_count": scan["git_internals"]["files"],
            "pre_submission_dir_at_scan_time_size": scan["pre_submission_dir"]["bytes"],
            "pre_submission_dir_at_scan_time_file_count": scan["pre_submission_dir"]["files"],
        },
        "dataset_inclusion_breakdown": {
            "include_immediately": {
                "files": len(inc_records),
                "bytes": sum(r["size_bytes"] for r in inc_records),
            },
            "review_required_before_inclusion": {
                "files": len(rev_records),
                "bytes": sum(r["size_bytes"] for r in rev_records),
                "paths": [r["relative_path"] for r in rev_records],
            },
            "exclude_from_dataset": {
                "non_node_modules_files": len(exc_records),
                "non_node_modules_bytes": sum(r["size_bytes"] for r in exc_records),
                "node_modules_files": nm["files"],
                "node_modules_bytes": nm["bytes"],
            },
            "estimated_includable_dataset_files_min": len(inc_records),
            "estimated_includable_dataset_files_max": len(inc_records) + len(rev_records),
            "estimated_includable_dataset_bytes_min": sum(r["size_bytes"] for r in inc_records),
            "estimated_includable_dataset_bytes_max": sum(r["size_bytes"] for r in inc_records) + sum(r["size_bytes"] for r in rev_records),
        },
        "category_breakdown": cat_counts,
        "extension_breakdown_excl_node_modules": ext_counts,
        "inaccessible_paths": scan["inaccessible_paths"],
    }

    (out_dir / "repository-statistics.json").write_text(
        json.dumps(stats, indent=2),
        encoding="utf-8",
    )
    print("Generated all Phase 2 CSV and JSON inventories successfully.")
    print(json.dumps(stats["summary_counts"], indent=2))
    print(json.dumps(stats["size_metrics_bytes"], indent=2))
    print(json.dumps(stats["dataset_inclusion_breakdown"], indent=2))


if __name__ == "__main__":
    main()
