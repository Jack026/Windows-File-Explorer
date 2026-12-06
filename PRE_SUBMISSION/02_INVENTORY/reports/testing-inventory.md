# Testing File Inventory — Phase 2

**Module Covered:** `MOD-13` (Test Sources)  
**Test Execution Policy in Phase 2:** **No tests were executed in Phase 2.** All counts and classifications come strictly from static inspection of `scripts/`. Test execution and verification belong to Phase 5.

---

## 1. Test Files Inventory (`scripts/*.ts` — 9 files, 83 defined test cases)

| Test File | Suite / Phase | Defined Cases | Lines | Size (B) | Framework & Mode | Target Modules |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| `scripts/run_qa_tests.ts` | Integration QA Suite | 10 | 253 | 11,484 | Custom TS `fetch` harness (`tsx`); imports `../dist-server/index.cjs` | `MOD-02`, `MOD-03`, `MOD-04`, `MOD-06` |
| `scripts/test_apps_engine.ts` | Apps & Utilities Engine Suite | 10 | 144 | 7,195 | Custom TS harness (`tsx`); direct imports from `../server/` | `MOD-07`, `MOD-08` |
| `scripts/test_phase1_core.ts` | Phase 1 Core Explorer Suite | 10 | 272 | 10,165 | Custom TS `fetch` harness (`tsx`); imports `../dist-server/index.cjs` | `MOD-02`, `MOD-03`, `MOD-04` |
| `scripts/test_phase2_storage.ts` | Phase 2 Storage Suite | 9 | 261 | 10,495 | Custom TS `fetch` harness (`tsx`); imports `../dist-server/index.cjs` | `MOD-02`, `MOD-06`, `MOD-08` |
| `scripts/test_phase3_apps.ts` | Phase 3 Applications Suite | 10 | 210 | 9,137 | Custom TS `fetch` harness (`tsx`); imports `../dist-server/index.cjs` | `MOD-02`, `MOD-07` |
| `scripts/test_phase4_utilities.ts` | Phase 4 Utilities Suite | 10 | 364 | 16,738 | Custom TS `fetch` harness (`tsx`); imports `../dist-server/index.cjs` | `MOD-02`, `MOD-04`, `MOD-06`, `MOD-08` |
| `scripts/test_phase5_system.ts` | Phase 5 System & Settings Suite | 10 | 224 | 10,024 | Custom TS `fetch` harness (`tsx`); imports `../dist-server/index.cjs` | `MOD-02`, `MOD-08`, `MOD-09` |
| `scripts/test_phase6_performance_security.ts` | Phase 6 Security & Perf Suite | 10 | 249 | 11,595 | Hybrid (`../server/*.ts` direct + `../dist-server/index.cjs` HTTP) | `MOD-02`, `MOD-04`, `MOD-05`, `MOD-08`, `MOD-09` |
| `scripts/test_scan_lifecycle.ts` | ScanManager Lifecycle Check | 4 | 66 | 3,051 | Standalone TS script importing `../server/scan-manager` | `MOD-06` |
| **Total** | **9 TS Test Scripts** | **83** | **2,043** | **91,920** | **No standard test runner (`vitest`/`jest`/`playwright`)** | **Backend & API only** |

*(Additional operational smoke script: `scripts/verify_launch.ps1` launches the unpacked Electron binary for 4 seconds and kills it; categorized under Category 3 Scripts.)*

---

## 2. Classification Against Standard Test Taxonomies

- **Unit Tests:** Only 4 security checks inside `test_phase6_performance_security.ts` (calling `validateAndSanitizePath`, `isProtectedSystemPath`, `sanitizeFileName`, `runPowerShellScript` directly) and `test_scan_lifecycle.ts` / `test_apps_engine.ts` function as direct module-level tests.
- **Integration / API Tests:** 7 scripts (`run_qa_tests.ts`, `test_phase1_core.ts`..`test_phase6_performance_security.ts`) boot the pre-compiled `dist-server/index.cjs` HTTP server on `127.0.0.1:3579` and exercise REST/SSE routes against temporary local Windows directories and live host registry/WMI/Shell COM.
- **Windows-Specific / Filesystem / Permission Tests:** Covered via live `Win32_LogicalDisk`, Shell COM Recycle Bin, `attrib +r`, Registry/AppX queries, `Get-Acl` on `C:\Windows` and user home (`test_phase1..5`).
- **Security Tests:** 4 tests in `test_phase6_performance_security.ts` (null-byte rejection, protected system paths, encoded PowerShell special characters, `127.0.0.1` loopback check).
- **Performance Benchmarks:** 6 tests in `test_phase6_performance_security.ts` + drive read benchmark in `test_phase5_system.ts`.
- **End-to-End / Frontend UI / Build / CI Tests:** **Absent.** Zero React component tests, zero Electron IPC tests, zero Playwright/Webdriver UI tests, and zero `"test"` script in `package.json`.
- **Test Fixtures / Mock Data / Raw Execution Logs:** **Absent as standalone files.** Test scripts dynamically construct temporary directories (`_test_workspace_`, `os.tmpdir()`) and clean them up at teardown. No raw saved `.log` files exist in the repository; only markdown summaries appear in `reports/TESTING-REPORT.md` and `release/PHASE1..6-RELEASE-REPORT.md`.

---

## 3. Structural & Reproducibility Risks Identified (For Phase 5)
1. **Stale Pre-Built Bundle Dependency:** `run_qa_tests.ts` and `test_phase1..6` import `../dist-server/index.cjs` instead of `../server/index.ts`. Uncommitted changes in `server/scanner.ts` and `server/scan-manager.ts` are **not** reflected unless `npm run build:server` is executed first!
2. **Side Effects on Host State:** Several tests interact with the live Windows Recycle Bin, `.cache/settings.json` (calling `/api/settings/reset` and `/api/settings/clear-cache`), and `.cache/storage-history.json`. Phase 5 must inspect and isolate/back up `.cache/` prior to execution.
3. **Unbacked Claims (`ST-01`–`ST-06`):** `reports/SAFETY-TEST-REPORT.md` cites test IDs `ST-01` through `ST-06`, which have no matching test script in `scripts/`.
4. **Count Reconciliation:** `README.md` and `PHASE6-RELEASE-REPORT.md` cite `59/59` tests (the sum of `test_phase1..6`: `10+9+10+10+10+10 = 59`), omitting the 24 additional test cases in `run_qa_tests.ts` (10), `test_apps_engine.ts` (10), and `test_scan_lifecycle.ts` (4).
