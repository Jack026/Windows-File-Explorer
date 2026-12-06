# Windows OS Integration Inventory — Phase 2

**Modules Covered:** `MOD-03`, `MOD-04`, `MOD-05`, `MOD-07`, `MOD-08`, `MOD-09`, `MOD-13`  
**Windows Integration Files:** 16 files (9 backend TypeScript modules + 5 PowerShell `.ps1` scripts + 2 Windows `.bat` scripts)  
**Native Binding Style:** Pure Node.js `child_process` (`execFile`, `exec`, `spawn`) invoking `powershell.exe`, `explorer.exe`, `attrib`, `reg`, `msiexec`, `code.cmd` — **no C++ N-API native addons or direct Win32 DLL FFI bindings** exist in the repository.

---

## 1. Windows Integration Mechanisms Verified in Code

| Integration Mechanism | Source File(s) | OS APIs / Commands Invoked | Invocation Method | Verified Scope & Notes |
| :--- | :--- | :--- | :--- | :--- |
| **PowerShell Encoded Runner** | `server/powershell-runner.ts` | `powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand <b64>` | `execFile` (UTF-16LE Base64) | Prevents shell quote expansion for callers using `runPowerShellScript`. Silently resolves empty string on error (`if (err) return resolve(stdout || '')`). |
| **Logical Drives & Fallback** | `server/windows-bridge.ts` | `Get-CimInstance Win32_LogicalDisk` | `runPowerShellScript` | Returns synthetic `C:` fallback (`512 GB`) if CIM query fails or returns empty. |
| **Recycle Bin Deletion** | `server/windows-bridge.ts` | `Microsoft.VisualBasic.FileIO.FileSystem` (`DeleteFile`, `DeleteDirectory`, `SendToRecycleBin`) | `runPowerShellScript` | Protected by `isProtectedSystemPath(targetPath)`. Note: docs cite `SHFileOperationW`, whereas code uses `.NET` VisualBasic FileIO assembly. |
| **Recycle Bin Inspect / Restore / Empty** | `server/utilities/index.ts` (`RecycleBinManager`) | `Shell.Application` COM `Namespace(10)`, `InvokeVerb("R&estore")`, `Clear-RecycleBin -Force` | `runPowerShellScript` | Caps enumeration at 300 items (`if ($count++ -ge 300) break`). |
| **Shell Launchers** | `server/windows-bridge.ts` | `explorer.exe <path>`, `explorer.exe /select,<path>`, `powershell.exe -NoExit`, `code.cmd` | `spawn` (`detached: true`) | `openInVSCode` uses `shell: true` with `code.cmd`. |
| **Win32 File Properties & Attributes** | `server/explorer-engine.ts` (`FilePropertiesEngine`) | `Get-Item -LiteralPath ...` `[System.IO.FileAttributes]`, `attrib +r/-r/+h/-h` | `runPowerShellScript` & `execAsync` | Size-on-disk uses arithmetic `4096`-byte ceiling calculation (not `GetCompressedFileSizeW`); `setAttributes` runs `execAsync('attrib ...')`. |
| **Win32 ACL & Permissions** | `server/permissions-engine.ts` (`PermissionsEngine`) | `Get-Acl -LiteralPath ...` (depth-4 JSON) + Node `fs.access` (`R_OK`, `W_OK`, `X_OK`) | `runPowerShellScript` & `fs.promises` | Extracts Owner, Group, `AreAccessRulesProtected`, and `Access` rules. |
| **Installed Apps Discovery** | `server/applications/discovery.ts`, `scripts/query_installed_apps.ps1` | Registry (`HKLM\...\Uninstall`, `WOW6432Node`, `HKCU\...\Uninstall`), `Get-AppxPackage`, `Get-Process` | `runPowerShellScript` & `spawn`/`execAsync` | `launchApp` / `openLocation` use `powershell -Command "Start-Process ..."` and `execAsync('explorer.exe ...')`. |
| **Deep Uninstaller & Registry Backup** | `server/applications/uninstaller.ts` | `Remove-AppxPackage`, `msiexec`, `reg export`, `Remove-Item`, `Get-CimInstance Win32_Service`, `Get-ScheduledTask` | `execAsync` (direct shell/PS string interpolation) | **Important:** Unlike `WindowsBridge`, `uninstaller.ts` invokes `execAsync` with raw interpolated PowerShell/`cmd` strings rather than `runPowerShellScript`. |
| **Windows Startup Manager** | `server/utilities/index.ts` (`StartupManager`) | `HKLM\...\Run`, `HKCU\...\Run`, `WOW6432Node\...\Run`, User & Common Startup folders | `runPowerShellScript` | Reads, categorizes, exports, and enables/disables entries (`Set-ItemProperty`/`Remove-ItemProperty`). |
| **Physical Disk Hardware & Read Benchmark** | `server/utilities/index.ts` (`DiskHardwareAnalyzer`) | `Get-CimInstance Win32_DiskDrive` (fallback `Win32_LogicalDisk`), `fs.open`/`fs.read` | `runPowerShellScript` & Node `fs` | `benchmarkDrive` repeatedly reads `kernel32.dll`/`ntdll.dll`/`explorer.exe` (or temp 20 MB file) via buffered OS I/O up to 50 MB (subject to Windows page cache). |

---

## 2. Standalone Windows PowerShell & Batch Scripts (`MOD-13`)

| File Path | Lines | Size (B) | Purpose | Notes |
| :--- | :---: | :---: | :--- | :--- |
| `scripts/query_installed_apps.ps1` | 47 | 2,187 | Queries x64/x86/HKCU Uninstall keys and `Get-AppxPackage` as JSON | Standalone mirror of discovery query logic. |
| `scripts/generate-icon.ps1` | 21 | 1,186 | Generates 256x256 violet drive PNG via `System.Drawing` | Output differs from committed `electron/icon.png` (`UR-01`). |
| `scripts/convert-png-to-ico.ps1` | 14 | 600 | Converts `electron/icon.png` to `electron/icon.ico` via `System.Drawing` | Helper script. |
| `scripts/generate_cert.ps1` | 25 | 1,305 | Generates self-signed `CodeSigningCert` for `CN=Jack026` and imports to Root/TrustedPublisher | Contains hardcoded PFX password (`UR-06`); flagged `review_required`. |
| `scripts/verify_launch.ps1` | 9 | 543 | Launches unpacked `release/.../Windows File Explorer.exe`, sleeps 4s, checks PID, kills process | Simple smoke test for packaged `.exe`. |
| `release/Install-Certificate.bat` | 9 | 379 | Runs `certutil -user -addstore "TrustedPublisher" "%~dp0certificate.cer"` | User trust helper for self-signed builds. |
| `release/Unblock-App.bat` | 7 | 448 | Runs PowerShell `Unblock-File` on `*.exe` in release directory | Removes SmartScreen Zone.Identifier ADS locally. |
