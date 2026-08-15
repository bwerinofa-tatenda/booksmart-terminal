' Runs a PowerShell script with no console window on the desktop.
'
' Usage, and this is exactly what the Scheduled Task action carries:
'   wscript.exe //B //Nologo "<repo>\scripts\run_hidden.vbs" "<script.ps1>" [args]
'
' WHY THIS FILE EXISTS, because -WindowStyle Hidden looks like the answer and is
' not. Measured 2026-08-15 by sampling process creation across one scheduled
' tick: the task's launch spawned OpenConsole.exe out of the WindowsTerminal
' package, from svchost, in the same second as its own powershell.EXE, and that
' powershell.EXE already carried -WindowStyle Hidden. This host has
' DelegationConsole and DelegationTerminal both set to all-zeros, which means
' "let Windows decide", and this build decides Windows Terminal. -WindowStyle is
' honoured by the classic console host and ignored by Windows Terminal, so the
' flag was live and doing nothing at all. The control sits in the same capture:
' console processes started by other tooling on this host got a plain conhost and
' never an OpenConsole. Only the task did.
'
' The fix is to give Task Scheduler a GUI-subsystem binary to launch, because no
' console is allocated for one, so no terminal is attached and there is nothing
' for Windows Terminal to host. wscript.exe is that binary. The PowerShell it
' then starts is created with SW_HIDE and never shows a window either.
'
' Rejected alternative, recorded so it is not retried: running the task as
' "whether user is logged on or not" puts it in session 0 and removes the window
' outright, but the escalation in docker_autoheal.ps1 launches the Docker Desktop
' GUI, which needs the interactive desktop session. Also rejected: repointing
' DelegationConsole at conhost, which would fix this task by changing how every
' console application on the machine behaves. That is the operator's preference
' to set, not this script's.
'
' //B is not decoration. It suppresses script errors and prompts, so a fault in
' here can never put a modal dialog on the desktop, which is the one way this
' file could cause the problem it exists to solve.

Option Explicit

Dim args, i, cmd, shell

Set args = WScript.Arguments

' No target is a caller error, not something to paper over with a default. It
' exits non-zero so a misconfigured task action shows up as a failed task rather
' than a silently successful one that heals nothing.
If args.Count < 1 Then
    WScript.Quit 2
End If

cmd = "powershell.exe -NoProfile -ExecutionPolicy Bypass -File """ & args(0) & """"

For i = 1 To args.Count - 1
    cmd = cmd & " " & args(i)
Next

Set shell = CreateObject("WScript.Shell")

' Run(command, intWindowStyle, bWaitOnReturn).
'   0    = SW_HIDE, the whole point of the file.
'   True = block until PowerShell exits. Two things depend on this and both are
'          easy to lose. The task's MultipleInstancesPolicy is IgnoreNew, which
'          only suppresses an overlapping run while the launched process is still
'          alive, and a real wedge recovery has run past the 5 minute period
'          before now. And Run only returns an exit code at all when it waits, so
'          LastTaskResult stays meaningful instead of always reading 0.
WScript.Quit shell.Run(cmd, 0, True)
