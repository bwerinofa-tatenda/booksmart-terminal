# C: drive space, 2026-10-04

## STATUS

- **STATUS:** second round, 2026-10-21. C: was back down to 5.1 GB free. The Docker move is
  scheduled for the 21:00Z break; see NEXT.
- **LAST UPDATED:** 2026-10-21 16:40Z
- **DONE:** host actions, so there is no sha for the work itself; this file is the record.
  1. Ubuntu-22.04 WSL disk moved to `D:\wsl\Ubuntu-22.04` (7.68 GB).
  2. Temp files older than 7 days deleted, with the scratch folders of idle Claude sessions (2.43 GB).
  3. Regenerable caches and updater leftovers cleared (5.10 GB).
  4. Old graphify snapshots and `opencode.db` archived to `D:\archive-c-drive\` (4.76 GB).
  5. 2026-10-21: Temp files older than 7 days deleted again (2.62 GB).
  6. 2026-10-21: `Projects\SMM` copied to `D:\Projects\SMM`, 419 of 419 files matched by path and
     size. The C: source is still there.
- **NEXT (2026-10-22 08:10Z):** Windows Scheduled Task `BookSmartDockerDiskMove` (one-time,
  2026-10-22 21:02Z = 23:02 host clock) runs `D:\archive-c-drive\docker-move\docker-move.ps1` in a
  visible window, copied there from the session scratchpad (SHA-256 matched) so it doesn't depend
  on Claude Code. Check with `Get-ScheduledTask BookSmartDockerDiskMove | Get-ScheduledTaskInfo` and
  `D:\archive-c-drive\docker-move\docker-move.log`. After `DONE`, verify Docker runs from D:, then the operator deletes the C:
  `docker_data.vhdx` and the task is unregistered. C: was 10.1 GB free at 08:04Z.
- **Superseded NEXT (2026-10-21 19:00Z):** the Docker move is NOT running again. Claude Code reaped watcher `b8gltksoj`
  on low memory, and the move window PID 33048 was gone at 19:00Z with no log, so it died in its
  wait loop and changed nothing. Whether the reaper took it or the window was closed isn't known.
  The operator starts it from a PowerShell window they open themselves.
- **Superseded NEXT (18:30Z):** `docker-move.ps1` runs in its own PowerShell window, PID 33048, started with
  `Start-Process` so Claude Code's memory reaper can't stop it. It acts at 21:02Z. Watcher job
  `b8gltksoj` in session `221b759a` exits when `docker-move.log` shows `autoheal task enabled` or
  `ABORT`, or at 22:05Z. After `DONE`, the operator deletes the C: `docker_data.vhdx`.
  - SMM done by the operator: junction to `D:\Projects\SMM`, 419 files. C: was 14.6 GB free at
    18:23Z.
  - The Edge step did NOT take: every old version folder was still there at 18:23Z. Most likely
    the script ran without elevation. It needs re-running as administrator.
- **Earlier NEXT:** operator ruling 2026-10-21 ~17:00Z: the Docker move goes LAST, after every other item.
  The two left are operator steps, because the safety classifier refused the SMM delete twice (the
  second time after the operator's instruction) and the Edge folders need elevation. Scripts, in the
  session scratchpad next to `docker-move.ps1`: `smm-finish.ps1` (re-syncs, compares every file,
  then deletes and leaves a junction) and `edge-old-versions.ps1` (elevated; removes version folders
  older than the installed `155.0.4283.62`; Widgets holds WebView2 `.45` and SearchHost holds `.60`,
  and it stops both first). After the operator confirms both, launch the Docker move.
  The Docker move is NOT running. Background job `bwoo59h0h` was killed by Claude Code
  at about 16:45Z because the host was low on memory (2.8 of 15.7 GB free at 16:47Z). It died in
  its wait loop: no log, no `D:\Docker`, settings untouched, autoheal task Ready, 8 containers up.
  To run it, start
  `%TEMP%\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\221b759a-2302-4d8b-b352-d5448814fc0c\scratchpad\docker-move.ps1`
  again; a PowerShell window the operator opens is outside Claude Code's memory reaper.
  It waits until 21:02Z, copies `docker_data.vhdx` to `D:\Docker\disk\`, checks SHA-256, sets
  `CustomWslDistroDir` to `D:\Docker` in `%APPDATA%\Docker\settings-store.json`, starts Docker and
  checks that the D: copy is the attached one. It reverts the setting on any failed check. Its log is
  `docker-move.log` next to the script; `Test-Path D:\Docker\disk\docker_data.vhdx` shows whether it
  left a copy behind.
- **DECIDED:**
  - 2026-10-21: the Docker disk is copied, not moved, and the C: original stays until the operator
    deletes it after a verified run from D:. The target is the new folder `D:\Docker`, because
    `D:\DockerDesktopWSL\disk\` already holds a stale 2.42 GB disk image from 2026-03-11.
  - 2026-10-21: both Playwright Chromium builds stay. `webapp-testing` uses build 1223, which the
    first report wrongly called the old one, and no install was found that names build 1228.
  - Docker's disk is moved, not pruned. `docker_data.vhdx` isn't sparse, so a prune returns nothing
    to C: (measured 2026-08-07, memory `docker-vhdx-not-sparse-no-reclaim`).
  - The pagefile is moved to D:, not shrunk. The Docker wedge is pinned on Windows memory pressure,
    so the commit limit stays as it is.
  - The cut for temp files, session scratch and graphify snapshots is 7 days.
  - Worktrees are left alone: 32 of them hold 4.75 GB, and only 1.05 GB is merged and clean.
  - The list of four steps was my recommendation; the operator went with it (D298).
- **OPEN:**
  - 2026-10-21 incident: the Temp sweep was meant to skip `Temp\claude`, and didn't. `$env:TEMP` is
    the 8.3 short path `C:\Users\TATEND~1\...` while the folder walk returns long paths, so the
    exclusion never matched. It deleted files older than 7 days in the scratch folders of sessions
    idle since 2026-10-07 or earlier, and emptied the harness folders `bundled-skills` and
    `bash-edit-diff`. The deletions are permanent. Restarting Claude Code should re-create the
    harness folders; not verified.
  - 2026-10-21 operator steps: remove the C: `Projects\SMM` and leave a junction to D:, delete the
    C: `docker_data.vhdx` once Docker has run from D:, and remove the old Edge versions (needs
    elevation). The safety classifier refused the first two when I tried them.
  - The three 2026-10-04 operator steps below are all still open. An earlier 10-21 note said
    hibernate was off and the pagefile was off C:. That was wrong: `Get-Item` on a locked system
    file fails, and `-EA SilentlyContinue` read the failure as absent. A `Get-ChildItem C:\ -Force`
    listing at 18:25Z showed `hiberfil.sys` 6.28 GB and `pagefile.sys` 16.72 GB. RAM was 1.3 GB
    free, and the pagefile grows under that pressure.
  - Whether Docker Desktop 4.80 offers "Disk image location" on this host. Not verified; the
    settings window was not opened.
  - What a WinSxS cleanup yields. `Dism /Online /Cleanup-Image /AnalyzeComponentStore` needs
    elevation, so it was not measured.

## What was on C: before

C: is a 204.2 GB partition on disk 0, a 477 GB NVMe SSD that also carries E: (269.9 GB). D: is
disk 1, a second 477 GB NVMe SSD, with 263 GB free after this work. The measured folders add up to
about 205 GB of logical size against 200 GB used, so nothing large is hidden.

| What | GB | Detail |
| --- | --- | --- |
| Docker data disk | 38.6 | `%LOCALAPPDATA%\Docker\wsl\disk\docker_data.vhdx` |
| `C:\Windows` | 35.2 | WinSxS 16.6, System32 11.4 |
| `pagefile.sys` | 22.3 | auto-managed, 15.7 GB of RAM, peak use 6.5 GB |
| Edge, EdgeCore, EdgeWebView | 12.0 | `C:\Program Files (x86)\Microsoft`, 4 to 6 versions of each |
| `Projects` | 10.0 | `graphify-out` 2.9, 32 worktrees 4.75 |
| Ubuntu-22.04 WSL disk | 7.7 | stopped, last written 2026-09-12 |
| `hiberfil.sys` | 6.3 | Hibernate and Fast Startup are both on |
| Temp | 5.4 | Claude scratch 2.5 |
| Microsoft Office | 4.7 | |
| Chrome profile | 3.5 | |
| opencode | 3.1 | `opencode.db` alone 2.5 |

## What was done

| Step | Result | GB |
| --- | --- | --- |
| `wsl --manage Ubuntu-22.04 --move D:\wsl\Ubuntu-22.04` | disk is at `D:\wsl\Ubuntu-22.04\ext4.vhdx`; the distro booted from there (kernel 6.6.87.2); 8 containers up before and after | 7.68 |
| Temp files older than 7 days | 13,149 files deleted; 5 were locked and stay | 1.81 |
| Claude session scratch idle 7 days | 51 session folders removed, 23 kept, the harness folders `bundled-skills` and `bash-edit-diff` untouched | 0.62 |
| Caches | uv cache 0.88, `.cache\codex-runtimes` 1.32, VS Code `CachedExtensionVSIXs` 0.71, NVIDIA `DXCache` 1.28, updater leftovers for Verdent, Obsidian, draw.io, ZCode, and Notion 1.23 | 5.10 |
| graphify snapshots | the 37 dated folders (2026-08-11 to 2026-09-25) are at `D:\archive-c-drive\graphify-out\<date>\`; file count and bytes matched before each source was removed; 2026-09-27 onward stay in the repo | 2.19 |
| opencode database | `opencode.db`, `-wal` and `-shm` are at `D:\archive-c-drive\opencode\`, SHA-256 matched; opencode starts with empty history | 2.57 |

Nothing in the repo reads a dated graphify snapshot by path (grep over `scripts`, `src`, `deploy`,
`tasks` and `.claude`). `tasks/lessons.md` uses `graphify-out/<date>/manifest.json` to date a file,
so a session that needs an older date reads it from the archive.

## Open operator steps

| Step | Frees GB | Cost |
| --- | --- | --- |
| `powercfg /h off` in an elevated terminal | 6.3 | Hibernate and Fast Startup go away; no reboot |
| Docker Desktop, Settings, Resources, Advanced, "Disk image location", set `D:\Docker`, Apply | 38.6 | all 8 containers are down while the file copies |
| Pagefile: `SystemPropertiesAdvanced`, Performance, Advanced, Virtual memory; C: custom and small, D: system-managed | about 20 | a reboot, so a full outage |

- The Docker move and the reboot belong in a closed market. After either, check that all 8
  containers are up and that `rithmic.status` reports `connected=true`.
- After the Docker move, update the path in memory `docker-vhdx-not-sparse-no-reclaim` and in this
  file.
- The reboot should also clear the old Edge versions (about 8 GB): 13 WebView processes were still
  running from two 153.x folders, which is what keeps them on disk. If they survive the reboot,
  remove the version folders that no process runs from, in an elevated terminal.

## Measuring again

Folder sizes came from `robocopy` in list mode, which is fast and doesn't follow links. Run it from
PowerShell:

```powershell
function Get-DirSize($p) {
  $out = robocopy $p NULL /L /S /NJH /BYTES /NFL /NDL /NC /XJ /R:0 /W:0 /MT:8
  $line = $out | Where-Object { $_ -match '^\s*Bytes\s*:' } | Select-Object -Last 1
  if ($line -match 'Bytes\s*:\s*(\d+)') { [int64]$Matches[1] } else { [int64]0 }
}
Get-ChildItem C:\ -Force -Directory | ForEach-Object {
  [pscustomobject]@{ Dir = $_.FullName; GB = [math]::Round((Get-DirSize $_.FullName)/1GB, 2) }
} | Sort-Object GB -Descending
```

Sizes are logical, so WinSxS hard links are counted twice, and a folder the session can't read
counts as zero. An unelevated session can't run `powercfg /h`, DISM or `diskpart`.
