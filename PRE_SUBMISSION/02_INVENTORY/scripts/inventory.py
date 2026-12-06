"""
Reusable, read-only repository inventory scanner for Phase 2 engineering dataset auditing.

Walks the repository tree, reconciles filesystem entries against Git index metadata,
separates original source from third-party dependencies, generated build artifacts,
and dataset preparation outputs, and outputs structured statistics without printing
or reading sensitive credential/secret values.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple


GENERATED_DIRS = {
    "dist",
    "dist-server",
    "dist-electron",
    ".cache",
}

GENERATED_PREFIXES = (
    "dist/",
    "dist-server/",
    "dist-electron/",
    ".cache/",
    "release/Windows-File-Explorer-win-x64/",
)

THIRD_PARTY_PREFIXES = (
    "node_modules/",
)

DATASET_PREP_PREFIXES = (
    "PRE_SUBMISSION/",
)

# 12 canonical file classes matching Phase 2 Section 3 specification
CAT_ORIGINAL_SOURCE = "1. Original application source"
CAT_TEST_SOURCE = "2. Test source code"
CAT_SCRIPTS = "3. Scripts"
CAT_CONFIGURATION = "4. Configuration"
CAT_DOCUMENTATION = "5. Documentation"
CAT_ENGINEERING_REPORTS = "6. Engineering reports"
CAT_BENCHMARK_DATA = "7. Benchmark data"
CAT_SECURITY_RECORDS = "8. Security records"
CAT_BUILD_RELEASE_CONFIG = "9. Build and release configuration"
CAT_THIRD_PARTY = "10. Third-party dependencies"
CAT_GENERATED = "11. Generated files"
CAT_OTHER = "12. Other"

BENCHMARK_REPORT_FILES = {
    "release/PERFORMANCE-REPORT.md",
    "reports/PERFORMANCE-REPORT.md",
}

SECURITY_RECORD_FILES = {
    "release/SECURITY-AUDIT-REPORT.md",
    "reports/SAFETY-TEST-REPORT.md",
}

DOC_FILES = {
    "README.md",
    "LICENSE",
    "release/FEATURE-COMPLETION-MATRIX.md",
    "release/KNOWN-LIMITATIONS.md",
    "release/PROJECT-ARCHITECTURE-REPORT.md",
    "resources/icons/README.txt",
}

CONFIG_FILES = {
    "package.json",
    "package-lock.json",
    "tsconfig.json",
    "vite.config.ts",
    "tailwind.config.js",
    ".gitignore",
}

BUILD_RELEASE_CONFIG_FILES = {
    "electron-builder.json",
    ".github/workflows/ci.yml",
    ".github/workflows/release.yml",
    "build/certificate.cer",
    "release/certificate.cer",
    "build/certificate.pfx",
}


@dataclass
class TrackedEntry:
    mode: str
    blob_sha: str
    stage: str
    rel_path: str


@dataclass
class FileRecord:
    relative_path: str
    filename: str
    extension: str
    size_bytes: int
    line_count: Optional[int]
    file_category: str
    directory: str
    git_status: str  # tracked_clean, tracked_modified, untracked, ignored_or_untracked
    is_git_tracked: bool
    source_classification: str  # original_source, original_artifact, third_party, generated, sensitive_excluded, anomalous_untracked
    dataset_inclusion: str  # include, review_required, exclude
    exclusion_reason: str
    module_id: str


def _run_git(repo_root: Path, args: List[str]) -> str:
    try:
        proc = subprocess.run(
            ["git", "-c", "core.quotepath=false", *args],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        return proc.stdout if proc.returncode == 0 else ""
    except OSError:
        return ""


def get_git_tracked_entries(repo_root: Path) -> Dict[str, TrackedEntry]:
    out = _run_git(repo_root, ["ls-files", "--stage"])
    entries: Dict[str, TrackedEntry] = {}
    for line in out.splitlines():
        if not line.strip() or "\t" not in line:
            continue
        meta, rel_path = line.split("\t", 1)
        parts = meta.split()
        if len(parts) == 3:
            entries[rel_path] = TrackedEntry(
                mode=parts[0],
                blob_sha=parts[1],
                stage=parts[2],
                rel_path=rel_path,
            )
    return entries


def get_git_status_map(repo_root: Path) -> Dict[str, str]:
    out = _run_git(repo_root, ["status", "--short", "-uall"])
    status_map: Dict[str, str] = {}
    for line in out.splitlines():
        if len(line) < 4:
            continue
        code = line[:2]
        rel = line[3:].strip()
        if rel.startswith('"') and rel.endswith('"'):
            rel = rel[1:-1]
        status_map[rel] = code
    return status_map


def count_lines_safe(file_path: Path, ext: str, size_bytes: int) -> Optional[int]:
    text_exts = {
        ".ts", ".tsx", ".js", ".cjs", ".mjs", ".json", ".md", ".txt",
        ".css", ".html", ".ps1", ".bat", ".yml", ".yaml", ".d.ts", "",
    }
    if ext.lower() not in text_exts or size_bytes > 5_000_000:
        return None
    if file_path.name in {"LICENSE", ".gitignore"} or ext.lower() in text_exts:
        try:
            with file_path.open("r", encoding="utf-8", errors="replace") as fh:
                return sum(1 for _ in fh)
        except OSError:
            return None
    return None


def map_module_id(rel_path: str) -> str:
    if rel_path.startswith("electron/") and rel_path.endswith(".cjs"):
        return "MOD-01"
    if rel_path in {"server/index.ts", "server/types.ts"}:
        return "MOD-02"
    if rel_path == "server/explorer-engine.ts":
        return "MOD-03"
    if rel_path in {"server/windows-bridge.ts", "server/powershell-runner.ts"}:
        return "MOD-04"
    if rel_path == "server/security.ts":
        return "MOD-05"
    if rel_path in {
        "server/scanner.ts",
        "server/scan-manager.ts",
        "server/cache.ts",
        "server/scan-history.ts",
    }:
        return "MOD-06"
    if rel_path.startswith("server/applications/") or rel_path == "scripts/query_installed_apps.ps1":
        return "MOD-07"
    if rel_path == "server/utilities/index.ts":
        return "MOD-08"
    if rel_path in {"server/permissions-engine.ts", "server/settings-engine.ts"}:
        return "MOD-09"
    if rel_path in {"src/main.tsx", "src/App.tsx", "src/index.css", "src/index.d.ts", "src/services/api.ts", "src/types/index.ts"} or rel_path.startswith("src/utils/"):
        return "MOD-10"
    if rel_path in {
        "src/components/Titlebar.tsx",
        "src/components/Sidebar.tsx",
        "src/components/Header.tsx",
        "src/components/DashboardView.tsx",
        "src/components/EnrichedListView.tsx",
        "src/components/GridView.tsx",
        "src/components/DualPaneView.tsx",
        "src/components/LiveInspector.tsx",
        "src/components/Modals.tsx",
        "src/components/explorer/TabBar.tsx",
        "src/components/explorer/FilePropertiesModal.tsx",
        "src/components/preview/AdvancedPreviewModal.tsx",
        "src/components/transfers/ActivityCenterDrawer.tsx",
        "src/components/drives/DrivesView.tsx",
    }:
        return "MOD-11"
    if rel_path.startswith("src/components/"):
        return "MOD-12"
    if (rel_path.startswith("scripts/") and (rel_path.endswith(".ts") or rel_path.endswith(".ps1"))) or rel_path in {
        "release/Install-Certificate.bat",
        "release/Unblock-App.bat",
    }:
        return "MOD-13"
    if rel_path in {
        "package.json",
        "package-lock.json",
        "tsconfig.json",
        "vite.config.ts",
        "tailwind.config.js",
        "electron-builder.json",
        "index.html",
        ".github/workflows/ci.yml",
        ".github/workflows/release.yml",
    }:
        return "MOD-14"
    return "UNMAPPED"


def classify_file(
    rel_path: str,
    is_tracked: bool,
    git_code: str,
) -> Tuple[str, str, str, str]:
    """
    Returns (file_category, source_classification, dataset_inclusion, exclusion_reason).
    """
    lower = rel_path.lower()

    if rel_path.startswith(THIRD_PARTY_PREFIXES):
        return (
            CAT_THIRD_PARTY,
            "third_party",
            "exclude",
            "Third-party npm dependencies (503 packages in node_modules/); covered via package-lock.json and Phase 1 third-party inventory.",
        )

    if rel_path.startswith(GENERATED_PREFIXES) or rel_path in {
        "release/Windows-File-Explorer.exe",
        "release/Windows-File-Explorer-Setup.exe",
    }:
        return (
            CAT_GENERATED,
            "generated",
            "exclude",
            "Generated build/runtime output or local cache (.cache/, dist/, dist-server/, release binaries); reproducible from source.",
        )

    if rel_path == "build/certificate.pfx":
        return (
            CAT_BUILD_RELEASE_CONFIG,
            "sensitive_excluded",
            "exclude",
            "Private self-signed PFX certificate keypair (gitignored); must never be included in public or Hashlist datasets.",
        )

    if rel_path == "tatus --short":
        return (
            CAT_OTHER,
            "anomalous_untracked",
            "exclude",
            "Accidental untracked CLI git log output dump containing raw personal email addresses (UR-07).",
        )

    # Original source code
    if rel_path.startswith(("src/", "server/")) or rel_path in {"electron/main.cjs", "electron/preload.cjs", "index.html"}:
        if rel_path == "src/index.d.ts":
            return (
                CAT_ORIGINAL_SOURCE,
                "original_source",
                "review_required",
                "Untracked local TypeScript module declaration file; owner must decide whether to commit or exclude before freeze (UR-10).",
            )
        return (CAT_ORIGINAL_SOURCE, "original_source", "include", "")

    # Test source code
    if rel_path.startswith("scripts/") and rel_path.endswith(".ts"):
        return (CAT_TEST_SOURCE, "original_source", "include", "")

    # Operational / setup scripts
    if (rel_path.startswith("scripts/") and rel_path.endswith(".ps1")) or lower.endswith(".bat"):
        if rel_path == "scripts/generate_cert.ps1":
            return (
                CAT_SCRIPTS,
                "original_source",
                "review_required",
                "Contains hardcoded self-signed test certificate password; requires Phase 10 redaction before delivery (UR-06).",
            )
        return (CAT_SCRIPTS, "original_source", "include", "")

    # Benchmark data / reports
    if rel_path in BENCHMARK_REPORT_FILES:
        return (CAT_BENCHMARK_DATA, "original_artifact", "include", "")

    # Security records
    if rel_path in SECURITY_RECORD_FILES:
        return (CAT_SECURITY_RECORDS, "original_artifact", "include", "")

    # Documentation
    if rel_path in DOC_FILES:
        if rel_path == "resources/icons/README.txt":
            return (
                CAT_DOCUMENTATION,
                "original_artifact",
                "review_required",
                "Describes icon pack with unverified provenance (UR-01).",
            )
        return (CAT_DOCUMENTATION, "original_artifact", "include", "")

    # Engineering reports
    if (rel_path.startswith("release/") or rel_path.startswith("reports/")) and lower.endswith(".md"):
        if rel_path == "reports/CLEANUP-REPORT.md":
            return (
                CAT_ENGINEERING_REPORTS,
                "original_artifact",
                "review_required",
                "Contains local Windows workstation path; requires Phase 10 path redaction.",
            )
        return (CAT_ENGINEERING_REPORTS, "original_artifact", "include", "")

    # Configuration
    if rel_path in CONFIG_FILES:
        return (CAT_CONFIGURATION, "original_artifact", "include", "")

    # Build and release config
    if rel_path in BUILD_RELEASE_CONFIG_FILES:
        if rel_path == "electron-builder.json":
            return (
                CAT_BUILD_RELEASE_CONFIG,
                "original_artifact",
                "review_required",
                "Contains hardcoded self-signed certificate password in signtoolOptions; requires Phase 10 redaction (UR-06).",
            )
        return (CAT_BUILD_RELEASE_CONFIG, "original_artifact", "include", "")

    # Icons / visual assets
    if rel_path.startswith("resources/icons/") or rel_path in {
        "electron/icon.ico",
        "electron/icon.png",
        "public/favicon.ico",
        "public/icon.ico",
        "public/icon.png",
    }:
        return (
            CAT_OTHER,
            "unverified_asset",
            "review_required",
            "Visual icon asset whose origin/license is unverified in repository metadata (UR-01).",
        )

    return (
        CAT_OTHER,
        "unclassified",
        "review_required",
        "Requires manual review before dataset inclusion.",
    )


def scan_repository(repo_root: Path) -> Dict:
    tracked_entries = get_git_tracked_entries(repo_root)
    status_map = get_git_status_map(repo_root)

    # Measure .git internals separately
    git_files = 0
    git_bytes = 0
    git_dir = repo_root / ".git"
    if git_dir.exists():
        for r, _, fs in os.walk(git_dir):
            for f in fs:
                git_files += 1
                try:
                    git_bytes += os.path.getsize(os.path.join(r, f))
                except OSError:
                    pass

    # Measure PRE_SUBMISSION separately
    prep_files = 0
    prep_bytes = 0
    prep_dir = repo_root / "PRE_SUBMISSION"
    if prep_dir.exists():
        for r, _, fs in os.walk(prep_dir):
            for f in fs:
                prep_files += 1
                try:
                    prep_bytes += os.path.getsize(os.path.join(r, f))
                except OSError:
                    pass

    non_nm_records: List[FileRecord] = []
    nm_file_count = 0
    nm_byte_count = 0
    nm_dir_count = 0
    nm_ext_counts: Dict[str, int] = {}
    nm_top_packages: Dict[str, Dict[str, int]] = {}
    total_dirs_excl_git_prep = 0
    inaccessible_paths: List[str] = []

    for root, dnames, fnames in os.walk(repo_root):
        rel_root = os.path.relpath(root, repo_root).replace("\\", "/")
        if rel_root == ".":
            rel_root_norm = ""
        else:
            rel_root_norm = rel_root

        # Exclude .git and PRE_SUBMISSION from baseline repository traversal
        if rel_root_norm == ".git" or rel_root_norm.startswith(".git/"):
            dnames[:] = []
            continue
        if rel_root_norm == "PRE_SUBMISSION" or rel_root_norm.startswith("PRE_SUBMISSION/"):
            dnames[:] = []
            continue

        # Prune .git and PRE_SUBMISSION from top-level subdir counting
        if rel_root_norm == "":
            dnames[:] = [d for d in dnames if d not in {".git", "PRE_SUBMISSION"}]

        total_dirs_excl_git_prep += len(dnames)

        if rel_root_norm == "node_modules" or rel_root_norm.startswith("node_modules/"):
            nm_dir_count += len(dnames)
            parts = rel_root_norm.split("/")
            pkg_key = parts[1] if len(parts) > 1 else None
            if pkg_key and len(parts) > 2 and parts[1].startswith("@"):
                pkg_key = f"{parts[1]}/{parts[2]}"
            for fn in fnames:
                key = pkg_key if pkg_key else fn
                bucket = nm_top_packages.setdefault(key, {"files": 0, "bytes": 0})
                fp = Path(root) / fn
                try:
                    sz = fp.stat().st_size
                except OSError as exc:
                    inaccessible_paths.append(f"{rel_root_norm}/{fn}: {exc}")
                    sz = 0
                nm_file_count += 1
                nm_byte_count += sz
                bucket["files"] += 1
                bucket["bytes"] += sz
                ext = Path(fn).suffix.lower() or "<none>"
                nm_ext_counts[ext] = nm_ext_counts.get(ext, 0) + 1
            continue

        for fn in fnames:
            fp = Path(root) / fn
            rel_path = f"{rel_root_norm}/{fn}" if rel_root_norm else fn
            try:
                sz = fp.stat().st_size
            except OSError as exc:
                inaccessible_paths.append(f"{rel_path}: {exc}")
                sz = 0

            ext = ".d.ts" if fn.endswith(".d.ts") else Path(fn).suffix.lower()
            is_tracked = rel_path in tracked_entries
            code = status_map.get(rel_path, "  " if is_tracked else "!!")
            if is_tracked:
                git_status = "tracked_modified" if code.strip() else "tracked_clean"
            elif code == "??":
                git_status = "untracked"
            else:
                git_status = "ignored_untracked"

            cat, src_cls, inc, exc_reason = classify_file(rel_path, is_tracked, code)
            line_cnt = count_lines_safe(fp, ext, sz) if src_cls in {"original_source", "original_artifact"} else None

            non_nm_records.append(
                FileRecord(
                    relative_path=rel_path,
                    filename=fn,
                    extension=ext or "<none>",
                    size_bytes=sz,
                    line_count=line_cnt,
                    file_category=cat,
                    directory=rel_root_norm or ".",
                    git_status=git_status,
                    is_git_tracked=is_tracked,
                    source_classification=src_cls,
                    dataset_inclusion=inc,
                    exclusion_reason=exc_reason,
                    module_id=map_module_id(rel_path),
                )
            )

    non_nm_records.sort(key=lambda r: r.relative_path.lower())

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "repo_root_name": repo_root.name,
        "git_internals": {
            "files": git_files,
            "bytes": git_bytes,
        },
        "pre_submission_dir": {
            "files": prep_files,
            "bytes": prep_bytes,
        },
        "node_modules": {
            "files": nm_file_count,
            "directories": nm_dir_count,
            "bytes": nm_byte_count,
            "top_level_package_dirs": len(nm_top_packages),
            "packages_breakdown": nm_top_packages,
            "extension_counts": nm_ext_counts,
        },
        "non_node_modules_records": [asdict(r) for r in non_nm_records],
        "total_directories_excl_git_and_presubmission": total_dirs_excl_git_prep,
        "tracked_entries": {k: asdict(v) for k, v in tracked_entries.items()},
        "status_map": status_map,
        "inaccessible_paths": inaccessible_paths,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only repository engineering inventory scanner.")
    parser.add_argument("--repo", default=".", help="Path to repository root")
    parser.add_argument("--json", action="store_true", help="Print JSON summary to stdout")
    args = parser.parse_args()

    result = scan_repository(Path(args.repo).resolve())
    if args.json:
        summary = {
            "generated_at_utc": result["generated_at_utc"],
            "non_node_modules_files": len(result["non_node_modules_records"]),
            "node_modules_files": result["node_modules"]["files"],
            "total_baseline_files": len(result["non_node_modules_records"]) + result["node_modules"]["files"],
            "total_directories_excl_git_and_presubmission": result["total_directories_excl_git_and_presubmission"],
            "git_tracked_files": len(result["tracked_entries"]),
            "git_internals_bytes": result["git_internals"]["bytes"],
        }
        print(json.dumps(summary, indent=2))
    else:
        print(
            f"Scanned {len(result['non_node_modules_records'])} project/build files + "
            f"{result['node_modules']['files']} node_modules files "
            f"({len(result['tracked_entries'])} Git-tracked)."
        )


if __name__ == "__main__":
    main()
