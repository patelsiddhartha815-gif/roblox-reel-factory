# detach.ps1 "<command line>" ["<workdir>"]  start a process OUTSIDE this chat session's process tree (a session restart kills everything inside it)
param([string]$cmd,[string]$dir='{ROOT}')
$a=@{CommandLine=$cmd;CurrentDirectory=$dir}
# console jobs run in a HIDDEN window (24 Dec 2026: a visible one was closed by hand and killed the voices); a bare .cmd path is hidden too (its window was closed by hand at 11:20 and killed a render); apps like Studio stay visible
if($cmd -match '^"?(cmd|python|powershell)|\.(cmd|bat)"?(\s|$)'){ $a.ProcessStartupInformation=New-CimInstance -ClassName Win32_ProcessStartup -ClientOnly -Property @{ShowWindow=[uint16]0} }
$r=Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments $a
Start-Sleep 1; $p=Get-CimInstance Win32_Process -Filter "ProcessId=$($r.ProcessId)"; "rc $($r.ReturnValue) pid $($r.ProcessId) session $($p.SessionId) (mine $((Get-Process -Id $PID).SessionId)) parent $((Get-Process -Id $p.ParentProcessId -ErrorAction SilentlyContinue).Name)"
