# Ownership Audit — Phase 1

**Project:** Windows File Explorer & Storage Intelligence Platform (`smart-explorer`)  
**Repository URL:** `https://github.com/Jack026/Windows-File-Explorer`  
**Declared Owner / GitHub Account:** `Jack026` (confirmed by repository owner during dataset preparation)  
**Audit Date:** 2026-12-06  
**Audit Status:** Technical Evidence Audit Only — **Not a Legal Sign-Off**

---

## 1. Purpose and Scope

This document separates verified ownership of the original repository source code from third-party open-source dependencies, external runtime/system components, visual assets, and AI-assisted contributions. No legal agreements, assignments, or certifications are signed or executed by this audit.

---

## 2. Original Project Ownership Evidence

| Evidence Source | Observed Value | File / Command Reference | Notes |
| :--- | :--- | :--- | :--- |
| **Git Remote (`origin`)** | `https://github.com/Jack026/Windows-File-Explorer.git` (fetch & push) | `git remote -v` | Matches declared repository and owner `Jack026`. |
| **`LICENSE`** | `Copyright (c) 2026 Jack026` (MIT License) | `LICENSE` | Added in commit `7fa66f5c` (2026-11-14). |
| **`package.json` (`author`)** | `"author": "Jack026"` | `package.json` | Updated from `""` to `"Jack026"` in commit `fd5492ce` (2026-11-14). |
| **`package.json` (`license`)** | `"license": "MIT"` | `package.json` | Added in commit `7fa66f5c` (2026-11-14). |
| **`package.json` (`repository` / `homepage` / `bugs`)** | **Absent** | `package.json` | Repository URL is not recorded inside `package.json`. |
| **`electron-builder.json`** | `"publisherName": "Jack026"` | `electron-builder.json` | Self-signed publishing metadata added in `fd5492ce`. |
| **`scripts/generate_cert.ps1` & `build/certificate.cer`** | `CN=Jack026, O=Windows File Explorer, C=US` | `scripts/generate_cert.ps1`, `build/certificate.cer`, `release/certificate.cer` | Self-signed X.509 code-signing certificate generated for local testing (`Thumbprint: D5A6480DF003A22BBEC8E1538EB670DF85730C68`). |
| **`README.md`** | Links to `https://github.com/Jack026/Windows-File-Explorer/releases` and `LICENSE` | `README.md` | Confirms GitHub repository slug and MIT licensing. |

---

## 3. Git Author and Contributor Attribution

Inspection of all Git refs (`main`, `github-main-history`, `remotes/origin/copilot/fix-release-job-failure`, `refs/stash`, `refs/original/refs/stash`, `refs/tags/v1.0.0`, `refs/tags/v1.0.1`) via `git shortlog -sne --all` and `git log --all` shows **two Git author identities** and **two AI co-author trailer identities** (all email addresses redacted for privacy):

| Identity Type | Observed Git Name | Commit Count (All Refs) | Observed Role / Branches | Verification Status |
| :--- | :--- | :---: | :--- | :--- |
| **Human Developer (Local Config)** | `Sourav Jyoti Sahariah` | 19 | Author on `main` (4 commits), `github-main-history` (6 commits), pre-rewrite/stash commits (9 commits) | Email redacted. Local workstation path matches `soura`. Owner linkage to `Jack026` confirmed by user, not cryptographically signed (no GPG/SSH commit signatures). |
| **GitHub Account / Coding Agent Runner** | `Jack026` | 2 | Author on `origin/copilot/fix-release-job-failure` (`60775fd6`, `232e3592`) | Email redacted (GitHub noreply pattern). Matches declared GitHub owner. |
| **AI Co-Author Trailer** | `Copilot` | 5 commits | `Co-authored-by` trailer on `3c96677d`, `7fa66f5c`, `7659e406`, `334c796a`, `4738357a` | Explicitly recorded in Git commit trailers. |
| **AI Coding Agent Trailer** | `copilot-swe-agent[bot]` | 1 commit | `Co-authored-by` trailer on `232e3592` (`Prevent implicit release publishing`) | Explicitly recorded in Git commit trailer on `origin/copilot/fix-release-job-failure`. |

### Ownership Distinction
1. **Original Engineering Code (`src/`, `server/`, `electron/`, `scripts/`, `reports/`, `release/*.md`, `.github/`):** Authored within the repository under `Sourav Jyoti Sahariah` / `Jack026` with documented GitHub Copilot co-authorship on specific commits (and prompt-driven development noted in `release/PHASE1-RELEASE-REPORT.md`). Subject to the project's MIT License (`Copyright (c) 2026 Jack026`), excluding any third-party assets or external dependencies.
2. **Third-Party Libraries & Runtimes (`package-lock.json`, `node_modules/`, `release/Windows-File-Explorer-win-x64/`):** Owned exclusively by their respective upstream authors and copyright holders under their individual open-source licenses (503 npm lockfile entries plus Electron/Chromium/FFmpeg binaries). **No ownership is claimed over third-party packages.**
3. **Host OS & External Services:** Microsoft Windows APIs / Win32 / WMI / Shell COM / `.NET Microsoft.VisualBasic.FileIO` and Google Fonts (`Inter`, `JetBrains Mono`) remain the property of their respective owners.
4. **Unverified Visual Assets (`resources/icons/`, `electron/icon.*`, `public/icon.*`):** Origin and copyright license of the raster master icon (`resources/icons/master-transparent-1254.png`) cannot be verified from repository metadata (see `unresolved-rights.md`).

---

## 4. Working Tree State Protection (Pre-Audit Baseline)

Before creating any `PRE_SUBMISSION/` files, `git status --short` was inspected. The working tree contains **uncommitted modifications and untracked files** that were preserved completely untouched:

- **Modified tracked files (7):**
  - `server/scan-manager.ts`
  - `server/scanner.ts`
  - `src/App.tsx`
  - `src/components/EnrichedListView.tsx`
  - `src/components/utilities/SystemUtilitiesView.tsx`
  - `src/services/api.ts`
  - `src/types/index.ts`
- **Untracked files (2):**
  - `src/index.d.ts` (CSS/SCSS/Sass/Less TypeScript module declarations)
  - `tatus --short` (2,493 bytes — contains output of a previous `git log --all --format=...` command, apparently created unintentionally by CLI redirection)

A read-only backup of `git status --short`, `git diff`, `src/index.d.ts`, and `tatus --short` was saved outside the repository workspace in the session scratch directory prior to writing any audit documents.

---

## 5. Summary of Ownership Findings and Gaps

1. **Confirmed:** Remote URL (`https://github.com/Jack026/Windows-File-Explorer.git`), `LICENSE` (`Jack026`), `package.json` author (`Jack026`), and `electron-builder.json` publisher (`Jack026`) align with the user's ownership confirmation.
2. **Dual Author Identity:** Git history uses `Sourav Jyoti Sahariah` locally and `Jack026` on the remote Copilot branch, without GPG/SSH commit signatures. This requires owner confirmation in dataset metadata (already confirmed by user prompt, though unverified cryptographically).
3. **Missing `package.json` Provenance Fields:** `repository`, `homepage`, and `bugs` fields are missing from `package.json`.
4. **Unverified Icon Asset Provenance:** `resources/icons/master-transparent-1254.png` (and derived `electron/icon.*` and `public/icon.*`) lacks author/license documentation.
5. **Owner Legal Sign-Off Pending:** This document records technical provenance facts only; any Hashlist data-submission warranty or contributor license certification must be reviewed and executed directly by the repository owner (`Jack026`).
