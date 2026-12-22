# madden17-nx (2026-12-15): runs one heavy command and logs physical memory while it runs. With -StopAt (a percentage)
# the command's whole process tree is stopped (only that tree, by its PID) when memory reaches it. The default, 0,
# never stops: the user removed the project's 99 % limit on 2026-12-15.
# Every 10 s a line goes to -Log: time, memory %, and the largest process in the tree (name, private MB).
#   powershell -File tools/mem_watchdog.ps1 -Log out/x_mem.log -Exe <exe> -ArgLine "<arguments>" [-Dir <folder>]
param([string]$Log = "out\mem_watchdog.log", [double]$StopAt = 0, [Parameter(Mandatory = $true)][string]$Exe,
      [string]$ArgLine = "", [string]$Dir = (Get-Location).Path)
$sp = @{ FilePath = $Exe; PassThru = $true; NoNewWindow = $true; WorkingDirectory = $Dir }
if ($ArgLine) { $sp.ArgumentList = $ArgLine }
$p = Start-Process @sp
$null = $p.Handle  # keeps the handle, so ExitCode is readable after exit
function Get-Tree([int]$root) {
    $all = Get-CimInstance Win32_Process | Select-Object ProcessId, ParentProcessId, Name, PrivatePageCount
    $ids = @($root); $i = 0
    while ($i -lt $ids.Count) { $ids += @($all | Where-Object { $_.ParentProcessId -eq $ids[$i] } | ForEach-Object { $_.ProcessId }); $i++ }
    $all | Where-Object { $ids -contains $_.ProcessId }
}
$peak = 0
while (-not $p.HasExited) {
    $o = Get-CimInstance Win32_OperatingSystem
    $pct = [math]::Round(100 - 100 * $o.FreePhysicalMemory / $o.TotalVisibleMemorySize, 1)
    if ($pct -gt $peak) { $peak = $pct }
    $tree = @(Get-Tree $p.Id)
    $big = $tree | Sort-Object PrivatePageCount -Descending | Select-Object -First 1
    $line = "{0:HH:mm:ss} mem {1}% peak {2}% top {3} {4} MB" -f (Get-Date), $pct, $peak, $big.Name, [math]::Round($big.PrivatePageCount / 1MB)
    Add-Content -Path $Log -Value $line
    if ($StopAt -gt 0 -and $pct -ge $StopAt) {
        Add-Content -Path $Log -Value "STOP: memory $pct% >= $StopAt%, stopping the tree of PID $($p.Id)"
        $tree | Sort-Object ProcessId -Descending | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
        exit 99
    }
    Start-Sleep -Seconds 10
}
Add-Content -Path $Log -Value ("exit {0}, memory peak {1}%" -f $p.ExitCode, $peak)
exit $p.ExitCode
