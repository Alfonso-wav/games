<#
.SYNOPSIS
  Valida que recursos de Godot cargan, sin editor, con timeout y PID propio (T-230, L-235).

.DESCRIPTION
  Lanza Godot 4.8 (_console) con --headless --path game -s tools/godot/headless_check.gd -- <recursos>
  vía Start-Process -PassThru. Guarda su PID; si vence -TimeoutSec mata SOLO ese PID y su árbol
  (taskkill /PID <pid> /T /F). Nunca mata por nombre. Avisa (sin bloquear) si ya hay otro Godot.
  Corre sobre game/ (con el editor abierto puede colgarse: entonces vence el timeout, sale 2).
  Log: game/tests/logs/headless_check_<fecha>.log

.EXAMPLE
  powershell -NoProfile -File tools/godot/headless_check.ps1 -Resource res://materials/characters/orox_v3_cloth.tres
  powershell -NoProfile -File tools/godot/headless_check.ps1 -Resource res://a.tres,res://b.tscn -TimeoutSec 30

  Salida: 0 todo carga, 1 errores, 2 timeout (proceso matado), 3 fallo de herramienta.
#>
[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)][string[]]$Resource,
  [int]$TimeoutSec = 60,
  [string]$Godot = $env:GODOT
)
$ErrorActionPreference = "Continue"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$project = Join-Path $repo "game"
$script = Join-Path $PSScriptRoot "headless_check.gd"

if (-not $Godot) {
  $pattern = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Packages\GodotEngine.GodotEngine_*\Godot_v*_win64_console.exe"
  $Godot = Get-ChildItem $pattern -ErrorAction SilentlyContinue | Sort-Object FullName -Descending |
    Select-Object -First 1 -ExpandProperty FullName
}
if (-not $Godot -or -not (Test-Path $Godot)) { Write-Host "TOOL_FAIL no encuentro Godot (usa -Godot o `$env:GODOT)"; exit 3 }

$others = @(Get-Process -Name "Godot*" -ErrorAction SilentlyContinue)
if ($others.Count -gt 0) {
  Write-Host ("AVISO hay {0} proceso(s) Godot en marcha (PID {1}); no se tocan. Con el editor abierto sobre game/ el chequeo puede colgarse (L-235)." -f $others.Count, ($others.Id -join ","))
}

$logDir = Join-Path $project "tests\logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$log = Join-Path $logDir "headless_check_$stamp.log"
$errFile = Join-Path $logDir "headless_check_$stamp.err.tmp"

$argList = @("--headless", "--path", "`"$project`"", "-s", "`"$script`"", "--") + ($Resource | ForEach-Object { "`"$_`"" })
$p = Start-Process -FilePath $Godot -ArgumentList $argList -PassThru -NoNewWindow `
  -RedirectStandardOutput $log -RedirectStandardError $errFile
# T-240: sin leer Handle, ExitCode sale $null con -PassThru y salida redirigida (el proceso pierde el handle).
$null = $p.Handle
$ownPid = $p.Id
Write-Host "LAUNCH pid=$ownPid timeout=${TimeoutSec}s"

$exit = 3
if ($p.WaitForExit($TimeoutSec * 1000)) {
  $p.WaitForExit()
  $exit = $p.ExitCode
  if ($null -eq $exit) { Write-Host "TOOL_FAIL ExitCode nulo"; $exit = 3 }
} else {
  Write-Host "TIMEOUT tras ${TimeoutSec}s: mato solo pid=$ownPid y su arbol"
  & taskkill /PID $ownPid /T /F 2>&1 | Out-Null
  $p.WaitForExit(5000) | Out-Null
  $exit = 2
}

Start-Sleep -Milliseconds 200
$out = @()
if (Test-Path $log) { $out += Get-Content $log }
if (Test-Path $errFile) { $out += Get-Content $errFile; Remove-Item $errFile -Force -ErrorAction SilentlyContinue }
$out | Set-Content $log
$out | Where-Object { $_ -match '^HCHECK|ERROR' } | Write-Host

if ($exit -ne 2) {
  $hasErr = @($out | Where-Object { $_ -match '^HCHECK ERROR' }).Count
  if ($exit -ne 0 -or $hasErr -gt 0) { $exit = 1 }
  $oks = @($out | Where-Object { $_ -match '^HCHECK OK' }).Count
  if ($exit -eq 0 -and $oks -ne $Resource.Count) { Write-Host "TOOL_FAIL ok=$oks esperados=$($Resource.Count)"; $exit = 1 }
}
Write-Host "LOG $log"
Write-Host "RESULT exit=$exit pid=$ownPid"
exit $exit
