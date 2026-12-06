# Repository Engineering Inventory — Phase 2

**Project:** Windows File Explorer & Storage Intelligence Platform (`smart-explorer`)  
**Repository:** `https://github.com/Jack026/Windows-File-Explorer`  
**Owner:** `Jack026`  
**Inventory Date:** 2026-12-06  
**Status:** Read-Only Inspection Complete (No Application Files or Git History Altered)

---

## 1. Phase 1 Carry-Forward Context

Review of `PRE_SUBMISSION/01_OWNERSHIP/` confirms MIT licensing (`Copyright (c) 2026 Jack026`) and repository provenance, while carrying forward unresolved items that constrain dataset inclusion in Phase 2:
- **Unverified Visual Assets (`UR-01`):** 38 icon files (`resources/icons/**`, `electron/icon.*`, `public/icon.*`) and `resources/icons/README.txt` lack author/license attribution and are marked `review_required`.
- **Hardcoded Test Signing Password & Private PFX (`UR-06`):** `build/certificate.pfx` (private keypair) is strictly **excluded**; `electron-builder.json` and `scripts/generate_cert.ps1` are flagged `review_required` for Phase 10 redaction.
- **PII / Path Cleanup (`UR-07`):** Untracked `tatus --short` (raw `git log` dump with emails) is **excluded**; `reports/CLEANUP-REPORT.md` (contains local workstation path) is flagged `review_required`.
- **Uncommitted Working Tree (`UR-10`):** 7 modified tracked files + untracked `src/index.d.ts` remain preserved untouched.

---

## 2. Executive Quantitative Summary

All metrics were computed deterministically by `PRE_SUBMISSION/02_INVENTORY/scripts/inventory.py` and `generate_inventory.py` (data recorded in `repository-statistics.json`):

| Metric | Exact Count / Size | Scope & Classification Notes |
| :--- | :---: | :--- |
| **Total Repository Files (Baseline, excl. `.git` & `PRE_SUBMISSION`)** | **17,642 files** | 233 non-`node_modules` files + 17,409 `node_modules` files |
| **Total Directories (excl. `.git` & `PRE_SUBMISSION`)** | **1,492 directories** | Includes `node_modules/` subdirectories |
| **Total Repository Size (excl. `.git` & `PRE_SUBMISSION`)** | **904,365,251 bytes** (~862.5 MB) | Dominated by `release/` binaries (657.6 MB) and `node_modules/` (238.7 MB) |
| **`.git` Internals (Tracked Separately)** | **91 files / 699,042,119 bytes** (~666.7 MB) | Includes un-GC'd pack objects from pre-rewrite history (`github-main-history` / `refs/original`) |
| **Original Application Source Files (Cat. 1)** | **54 files** (**783,633 bytes**) | `src/` (34), `index.html` (1), `server/` (17), `electron/*.cjs` (2) |
| **Test Source Files (Cat. 2)** | **9 files** (**91,920 bytes**) | `scripts/*.ts` containing **83** defined test cases |
| **Operational / Build Scripts (Cat. 3)** | **7 files** (**4,612 bytes**) | `scripts/*.ps1` (5) + `release/*.bat` (2) |
| **Combined Original Code & Scripts (Cat. 1–3)** | **70 files** (**880,165 bytes**) | ~859.5 KB of original engineering code |
| **Logical Software Modules** | **14 modules** | `MOD-01` through `MOD-14` (`modules-inventory.csv`) |
| **Frontend Files (`src/`, `index.html`)** | **35 files** | 34 in `src/` + `index.html` |
| **Backend Files (`server/`)** | **17 files** | 13 root `server/` files + 4 in `server/applications/` |
| **Electron Runtime Code (`electron/*.cjs`)** | **2 files** | `electron/main.cjs`, `electron/preload.cjs` (+ 2 binary icon files) |
| **Windows Integration Files** | **16 files** | 9 backend Windows-bridge/API modules + 5 `.ps1` + 2 `.bat` |
| **TypeScript / JavaScript Files (Original Repo)** | **60 TS / 3 JS** | `.ts` (34), `.tsx` (25), `.d.ts` (1 untracked); `.cjs` (2), `.js` (`tailwind.config.js`) |
| **Python Files (Original Repo)** | **0 files** | Python is used only in Phase 2 audit scripts under `PRE_SUBMISSION/02_INVENTORY/scripts/` |
| **Configuration Files (Cat. 4) & Build/Release Config (Cat. 9)** | **6 + 6 = 12 files** | 12 config/workflow/cert files (1 excluded private key: `build/certificate.pfx`) |
| **Documentation (Cat. 5) & Reports/Benchmarks/Security (Cat. 6–8)** | **6 + 20 = 26 files** | 24 `.md` files + `LICENSE` + `resources/icons/README.txt` |
| **Git-Tracked Files (`git ls-files`)** | **146 files** | 139 clean + 7 modified in working tree |
| **Untracked / Ignored Files (excl. `PRE_SUBMISSION`)** | **17,496 total (87 non-`node_modules`)** | 84 generated outputs, 1 private key, 1 anomalous dump (`tatus --short`), 1 `src/index.d.ts`, + 17,409 `node_modules` |

---

## 3. Classification Breakdown (12 Canonical Categories)

| Category | File Count | Size (Bytes) | Lines (Text) | Dataset Disposition |
| :--- | :---: | :---: | :---: | :--- |
| **1. Original application source** | 54 | 783,633 | 17,973 | 53 `include`, 1 `review_required` (`src/index.d.ts`) |
| **2. Test source code** | 9 | 91,920 | 2,043 | 9 `include` |
| **3. Scripts** | 7 | 4,612 | 137 | 6 `include`, 1 `review_required` (`scripts/generate_cert.ps1`) |
| **4. Configuration** | 6 | 252,188 | 7,333 | 6 `include` |
| **5. Documentation** | 6 | 24,992 | 298 | 5 `include`, 1 `review_required` (`resources/icons/README.txt`) |
| **6. Engineering reports** | 16 | 85,204 | 1,351 | 15 `include`, 1 `review_required` (`reports/CLEANUP-REPORT.md`) |
| **7. Benchmark data** | 2 | 5,479 | 94 | 2 `include` (Markdown reports; no raw CSV/JSON logs exist) |
| **8. Security records** | 2 | 6,921 | 117 | 2 `include` (claims require Phase 7 verification) |
| **9. Build and release configuration** | 6 | 6,781 | 109 | 4 `include`, 1 `review_required` (`electron-builder.json`), 1 `exclude` (`build/certificate.pfx`) |
| **10. Third-party dependencies** | 17,409 | 238,726,878 | — | `exclude` (`node_modules/` across 347 top-level package/root entries) |
| **11. Generated files** | 84 | 660,335,342 | — | `exclude` (`dist/`, `dist-server/`, `.cache/`, `release/*.exe`, `release/Windows-File-Explorer-win-x64/`) |
| **12. Other** | 41 | 4,041,301 | — | 40 `review_required` (icon assets), 1 `exclude` (`tatus --short`) |

---

## 4. Potentially Eligible Dataset Records & Storage Estimate

It is essential to distinguish **raw file counts** from **Hashlist engineering dataset records**:
- **Immediately Includable Clean Files:** **102 files** (**1,252,097 bytes** / ~1.19 MB).
- **Review-Required Files (Pending Redaction / Rights Confirmation):** **45 files** (**4,045,683 bytes** / ~3.86 MB) — 40 visual icons (`UR-01`), `resources/icons/README.txt`, `electron-builder.json` (`UR-06`), `scripts/generate_cert.ps1` (`UR-06`), `reports/CLEANUP-REPORT.md` (local path), and `src/index.d.ts` (`UR-10`).
- **Estimated Includable Dataset Payload Size (Source + Docs + Config, excl. Git history):** **1.19 MB to 5.05 MB** (excluding `.git/`, `node_modules/`, and generated release binaries).
- **Estimated Engineering Records (Non-File-Granularity):**
  - **14** logical architecture/code modules (`MOD-01`–`MOD-14`)
  - **2** Git commit lineages with **21** total commits (only **4** commits on active `main`; **6** on `github-main-history`; **2** on `origin/copilot/fix-release-job-failure`)
  - **9** test scripts defining **83** test assertions (execution pending Phase 5)
  - **24** Markdown engineering docs/reports (with verified discrepancies requiring audit before final delivery)
  - **0** exported defect tickets (historical fix evidence limited to commit logs, uncommitted diffs, and narrative cleanup reports — to be investigated in Phase 4)

---

## 5. Companion Inventories & Subsystem Reports

- **CSV/JSON Inventories (`PRE_SUBMISSION/02_INVENTORY/`):**
  - `repository-statistics.json`
  - `source-files.csv`
  - `modules-inventory.csv`
  - `documentation-inventory.csv`
  - `test-files-inventory.csv`
  - `configuration-inventory.csv`
  - `git-tracked-files.csv`
  - `dataset-eligibility-matrix.csv`
  - `excluded-files.csv`
- **Subsystem Deep-Dive Reports (`PRE_SUBMISSION/02_INVENTORY/reports/`):**
  - `frontend-inventory.md`
  - `backend-inventory.md`
  - `electron-inventory.md`
  - `windows-integration-inventory.md`
  - `testing-inventory.md`
  - `documentation-review.md`
  - `dependency-inventory.md`
- **Reusable Automation Scripts (`PRE_SUBMISSION/02_INVENTORY/scripts/`):**
  - `inventory.py` & `generate_inventory.py`
