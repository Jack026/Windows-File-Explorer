# Provenance Record — Phase 1

**Project:** Windows File Explorer & Storage Intelligence Platform (`smart-explorer`)  
**Repository:** `https://github.com/Jack026/Windows-File-Explorer`  
**Audit Date:** 2026-12-06

---

## 1. Repository & Branch Provenance

Read-only inspection of `.git` references (`git show-ref`, `git branch -vv -a`, `git tag -l`, `git log --all --graph`) reveals **four distinct reference groups** spanning two non-linear commit histories (2026-11-13 to 2026-11-14):

| Ref Name | Tip Commit | Ref Type | Notes |
| :--- | :--- | :--- | :--- |
| `refs/heads/main` (`* main`) | `fd5492ce` | Local branch (tracks `origin/main`) | Current active branch; 4 commits (`3c96677d` -> `7fa66f5c` -> `7659e406` -> `fd5492ce`). |
| `refs/remotes/origin/main` | `fd5492ce` | Remote-tracking branch | Identical to local `main`. |
| `refs/heads/github-main-history` | `4738357a` | Local branch (no remote) | Earlier 6-commit development history (`82612049` -> `402fc5e0` -> `a4371116` -> `bbff4a49` -> `dc42b9c1` -> `4738357a`). |
| `refs/remotes/origin/copilot/fix-release-job-failure` | `232e3592` | Remote-tracking branch | Branched from `7fa66f5c`; 2 commits (`60775fd6`, `232e3592`) by `Jack026` + `copilot-swe-agent[bot]`. |
| `refs/stash` | `9e35f7a8` | Stash commit | `"On main: preserve release matrix change during push cleanup"` (+1 line in `release/FEATURE-COMPLETION-MATRIX.md`) parented on `4738357a`. |
| `refs/original/refs/stash` | `8087b4e4` | History-rewrite backup ref | Pre-rewrite stash (`git filter-branch` / `filter-repo` artifact) parented on `334c796a` + index commit `1b44574b`. |
| `refs/tags/v1.0.0` | `440354a2` -> `7fa66f5c` | Annotated tag | `"Windows File Explorer v1.0.0"` pointing to `7fa66f5c`. |
| `refs/tags/v1.0.1` | `8f7112e4` -> `7659e406` | Annotated tag | `"Windows File Explorer v1.0.1"` pointing to `7659e406`. |

---

## 2. Commit-by-Commit Provenance Table (All Refs)

*(Note: All contributor email addresses have been redacted from this public report.)*

### 2.1 Active Branch (`main`)

| Short SHA | Author | Date | Subject | AI Co-Author Trailer | Parent(s) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `3c96677d` | `Sourav Jyoti Sahariah` | 2026-11-14 | `Initial commit` | `Copilot` | *(root)* |
| `7fa66f5c` | `Sourav Jyoti Sahariah` | 2026-11-14 | `chore: complete repository release setup` | `Copilot` | `3c96677d` |
| `7659e406` | `Sourav Jyoti Sahariah` | 2026-11-14 | `fix: publish release assets through GitHub Actions` | `Copilot` | `7fa66f5c` |
| `fd5492ce` | `Sourav Jyoti Sahariah` | 2026-11-14 | `feat: add code signing certificate generation and installation scripts` | None | `7659e406` |

### 2.2 Remote Copilot Agent Branch (`origin/copilot/fix-release-job-failure`)

| Short SHA | Author | Date | Subject | AI Co-Author Trailer | Parent(s) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `60775fd6` | `Jack026` | 2026-11-14 | `Initial plan` | None | `7fa66f5c` |
| `232e3592` | `Jack026` | 2026-11-14 | `Prevent implicit release publishing` | `copilot-swe-agent[bot]` | `60775fd6` |

### 2.3 Preserved Earlier Local History (`github-main-history` & Pre-Rewrite Lineage)

| Short SHA | Lineage | Author | Date | Subject | AI Co-Author Trailer | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `156b8e5a` | Pre-rewrite (via `refs/original/refs/stash`) | `Sourav Jyoti Sahariah` | 2026-11-13 | `first commit` | None | Included 18,758 files (`node_modules/`, `dist/`, `release/` binaries). |
| `3a4cb587` | Pre-rewrite | `Sourav Jyoti Sahariah` | 2026-11-13 | `feat: add ScanHistoryView component for tracking and comparing storage scans` | None | Also added `ActivityCenterDrawer`. |
| `749f1413` | Pre-rewrite | `Sourav Jyoti Sahariah` | 2026-11-13 | `r` | None | Incremental work-in-progress commit. |
| `895fbaf6` | Pre-rewrite | `Sourav Jyoti Sahariah` | 2026-11-13 | `pushh` | None | Incremental work-in-progress commit. |
| `68f3b342` | Pre-rewrite | `Sourav Jyoti Sahariah` | 2026-11-14 | `feat: add security and validation module for Windows file paths` | None | Added `server/security.ts`, `PermissionsView`, `SettingsView`. |
| `334c796a` | Pre-rewrite | `Sourav Jyoti Sahariah` | 2026-11-14 | `chore: ignore generated build artifacts` | `Copilot` | Updated `.gitignore`. |
| `82612049` | `github-main-history` | `Sourav Jyoti Sahariah` | 2026-11-13 | `first commit` | None | Rewritten counterpart of `156b8e5a` without `node_modules/` and `release/` binaries (182 files). |
| `402fc5e0` | `github-main-history` | `Sourav Jyoti Sahariah` | 2026-11-13 | `feat: add ScanHistoryView component for tracking and comparing storage scans` | None | Rewritten counterpart of `3a4cb587`. |
| `a4371116` | `github-main-history` | `Sourav Jyoti Sahariah` | 2026-11-13 | `r` | None | Rewritten counterpart of `749f1413`. |
| `bbff4a49` | `github-main-history` | `Sourav Jyoti Sahariah` | 2026-11-13 | `pushh` | None | Rewritten counterpart of `895fbaf6`. |
| `dc42b9c1` | `github-main-history` | `Sourav Jyoti Sahariah` | 2026-11-14 | `feat: add security and validation module for Windows file paths` | None | Rewritten counterpart of `68f3b342`. |
| `4738357a` | `github-main-history` | `Sourav Jyoti Sahariah` | 2026-11-14 | `chore: ignore generated build artifacts` | `Copilot` | Rewritten counterpart of `334c796a`. |

---

## 3. Verified Tree Equivalence & History Consolidation

Direct Git tree inspection (`git rev-parse '4738357a^{tree}'` vs `git rev-parse '3c96677d^{tree}'`) confirms **identical Git tree SHA** `51357b6269742a898dbabc9f960ab40642befed4` (`git diff --stat 4738357a 3c96677d` produces zero differences).

**Verified Reconstruction of Events:**
1. Initial commits (`156b8e5a`–`334c796a`) included generated artifacts (`node_modules/`, `release/*.exe`, `release/Windows-File-Explorer-win-x64/`, `dist/`).
2. A history rewrite stripped the 18,576 generated/dependency files (leaving `refs/original/refs/stash` as an artifact and producing the `github-main-history` lineage `82612049`–`4738357a`).
3. On 2026-11-14, the codebase state at `4738357a` was consolidated into an orphan root commit `3c96677d` (`Initial commit`, `Co-authored-by: Copilot`) on `main`, followed by CI/CD/licensing setup (`7fa66f5c`), release publishing fix (`7659e406`), and code-signing scripts (`fd5492ce`).

---

## 4. AI-Assisted Development Evidence

The following AI-assisted development evidence was directly observed in repository files and Git metadata:

1. **Git Trailers (`Co-authored-by`):**
   - `Copilot` is explicitly listed as co-author on 5 commits (`3c96677d`, `7fa66f5c`, `7659e406`, `334c796a`, `4738357a`).
   - `copilot-swe-agent[bot]` is explicitly listed as co-author on `232e3592`, paired with branch `origin/copilot/fix-release-job-failure` and `Initial plan` commit `60775fd6`.
2. **Release Documentation Reference:**
   - `release/PHASE1-RELEASE-REPORT.md` (line 13) explicitly states: *"Phase 1 of the Ultimate Master Prompt V2 has been fully implemented, tested, and verified..."*, indicating prompt-orchestrated / AI-assisted implementation workflows during earlier phased development prior to commit `156b8e5a`/`3c96677d`.
3. **Unverifiable Granularity:**
   - Because all core application code entered Git in a single baseline snapshot (`156b8e5a` / `82612049` / `3c96677d`) rather than fine-grained feature-by-feature commits, the exact line-level split between human-written code and AI-assisted code cannot be determined solely from Git blame/history.

---

## 5. Binary, Certificate, and Asset Provenance

| Artifact | Tracked in Git? | Provenance / Notes |
| :--- | :--- | :--- |
| `scripts/generate-icon.ps1` | Yes | PowerShell System.Drawing script that draws a simple violet drive icon to `electron/icon.png`. |
| `resources/icons/master-transparent-1254.png`, `electron/icon.png`, `public/icon.png` | Yes | All three share identical SHA-256 `A11462FE3EDDBF71A488A3DD474799E65B105AF2E788F12E523D339DEACA1D0D` (684,386 bytes). Does **not** match `scripts/generate-icon.ps1` output (256x256 script vs 1254px PNG). PNG has zero metadata chunks (`IHDR`, `IDAT`, `IEND` only). `resources/icons/README.txt` describes a `tauri/` subfolder despite Electron stack. Origin unverified. |
| `electron/icon.ico`, `public/icon.ico`, `public/favicon.ico`, `resources/icons/Windows-File-Explorer.ico` | Yes | All four share identical SHA-256 `234287712B5A224B813881EA82D17F5D0AD43A6FDB03D642DB31FD69732A46AA` (85,701 bytes). |
| `build/certificate.cer`, `release/certificate.cer` | Yes | Public X.509 certificate (`CN=Jack026, O=Windows File Explorer, C=US`, valid `2026-11-14` to `2031-11-14`) generated by `scripts/generate_cert.ps1`. |
| `build/certificate.pfx` | No (`.gitignore`: `build/*.pfx`) | Private code-signing PFX present locally (2,758 bytes). **Must never be included in any public or Hashlist dataset.** |
| `electron-builder.json` & `scripts/generate_cert.ps1` | Yes | Both contain a hardcoded self-signed PFX certificate password (`[REDACTED]`). |
| `release/Windows-File-Explorer-Setup.exe`, `release/Windows-File-Explorer.exe`, `release/Windows-File-Explorer-win-x64/` | No (`.gitignore`) | Local packaged Windows x64 Electron artifacts present on disk (untracked). |
| `.cache/settings.json` | No (`.gitignore`) | Local runtime settings cache present on disk (813 bytes). |
| `tatus --short` | No (untracked) | Leftover 2,493-byte file containing `git log` output (including raw email addresses). Must be excluded/redacted before packaging. |
