# legobatman3-nx (from legomovie-nx): the Switch package. Adapted 2026-12-22 from katamari-nx's tools/package_switch.ps1 (the base, as
# ncaa14-nx carries it), cut down to what this port has: no configs/ set, no DLC, no guard NRO, no forwarder NPDM.
#   builds/<date>_<time>_<name>/
#     COPY_TO_SD_switch_legobatman3-nx/   legobatman3-nx.nro, legobatman3.toml (dist/switch/legobatman3-nx: the player's options
#                                       with logs on), deko3d_shaders.bin when one was made (compiled shader code),
#                                       game_root/ (your own game files: never in the package unless -GameRoot)
#     legobatman3-nx.elf                  the unstripped ELF of this NRO (console profiles and crash addresses map to it)
#     source_<commit>.tgz               the source snapshot (git archive of the commit; no game data, no generated code)
#     README.txt, PACKAGE_NOTES.txt
# Nothing of the game's data goes in by default: the NRO holds the recompiled code and the translated shaders.
# -GameRoot copies an extracted disc into game_root for your own SD card only; never into git, never uploaded.
#   powershell -File tools/package_switch.ps1 -Name first_test [-Build app\out\switch] [-Notes <file>] [-GameRoot <dir>]
# legobatman3-nx (2026-12-24): -Training puts tools/switch/pgo_training_legobatman3.toml in as legobatman3.toml (logs,
# FPS, the sampling CPU profiler on) for the PGO training NRO (app\out\switch-pgo-gen).
param([string]$Name = "package", [string]$Build = "app\out\switch", [string]$Notes = "", [string]$GameRoot = "",
      [switch]$Training)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$free = (Get-PSDrive D).Free / 1GB
if ($free -lt 2) { throw ("D: has {0:N1} GB free: not packaging" -f $free) }
$b = Join-Path $root $Build
$nro = Join-Path $b "renut.nro"
$elf = Join-Path $b "renut"
if (-not (Test-Path $nro)) { throw "no NRO at $nro" }
$stamp = Get-Date -Format "yyyy-MM-dd_HHmm"
$out = Join-Path (Split-Path -Parent $root) "builds\${stamp}_$Name"
$sd = Join-Path $out "COPY_TO_SD_switch_legobatman3-nx"
New-Item -ItemType Directory -Force $sd, (Join-Path $sd "game_root") | Out-Null
Copy-Item $nro (Join-Path $sd "legobatman3-nx.nro")
# The one toml the NRO reads (src/renut_app.h): legobatman3.toml with the built-in settings (KATAMARI_BUILTIN_CONFIG, the
# base's name), renut.toml in a build without them. Under any other name it does nothing on the console.
$builtin = Select-String -Path (Join-Path $b "CMakeCache.txt") -Pattern "^KATAMARI_BUILTIN_CONFIG:BOOL=ON" -Quiet
if (-not $builtin) { throw "$b was built without the built-in settings (KATAMARI_BUILTIN_CONFIG=OFF): no package toml for that" }
$toml = if ($Training) { "tools\switch\pgo_training_legobatman3.toml" } else { "dist\switch\legobatman3-nx\legobatman3.toml" }
Copy-Item (Join-Path $root $toml) (Join-Path $sd "legobatman3.toml")
$cache = Join-Path $root "out\deko3d_shaders\deko3d_shaders.bin"
if (Test-Path $cache) { Copy-Item $cache $sd }
if ($GameRoot) {
    $need = ((Get-ChildItem $GameRoot -Recurse -File | Measure-Object -Sum Length).Sum + 1GB) / 1GB
    if ((Get-PSDrive D).Free / 1GB -lt $need) { throw ("D: has too little space for the game files ({0:N1} GB needed)" -f $need) }
    & robocopy $GameRoot (Join-Path $sd "game_root") /E /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy of the game files failed ($LASTEXITCODE)" }
} else {
    Set-Content -Path (Join-Path $sd "game_root\PUT_YOUR_GAME_FILES_HERE.txt") -Encoding ascii -Value `
        "Extract your own LEGO Batman 3: Beyond Gotham (Xbox 360) disc here: Default.xex, GAME.DAT, GAME0.DAT, GAME1.DAT, GAME2.DAT and the rest (README.txt)."
}
if (Test-Path $elf) { Copy-Item $elf (Join-Path $out "legobatman3-nx.elf") }
Copy-Item (Join-Path $root "dist\switch\README.txt") $out
if ($Notes) { Copy-Item $Notes (Join-Path $out "PACKAGE_NOTES.txt") }
if ($Training) {
    Copy-Item (Join-Path $root "tools\switch\pgo_training_steps.txt") (Join-Path $out "STEPS.txt")
    Copy-Item (Join-Path $root "tools\switch\pgo_training_legobatman3_no_profiler.toml") (Join-Path $out "legobatman3_no_profiler.toml")
}
Push-Location $root
try {
    $sha = (& git rev-parse --short=12 HEAD).Trim()
    & git archive --format=tar.gz -o (Join-Path $out "source_$sha.tgz") HEAD
} finally { Pop-Location }
$md5 = (Get-FileHash -Algorithm MD5 (Join-Path $sd "legobatman3-nx.nro")).Hash.ToLower()
Write-Output "package: $out"
Write-Output ("NRO {0:N1} MB, md5 {1}; commit {2}" -f ((Get-Item (Join-Path $sd "legobatman3-nx.nro")).Length / 1MB), $md5, $sha)
Get-ChildItem -Recurse $out | Where-Object { -not $_.PSIsContainer } | Select-Object FullName, Length | Format-Table -AutoSize
