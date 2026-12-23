<#
.SYNOPSIS
  Tests y humo de Godot SIN el editor (T-059). Corre en paralelo al editor abierto sin pisarlo.

.DESCRIPTION
  1. Espeja game/ (y design/data + design/narrative, que lee el test de sincronía) en una copia
     temporal con robocopy /MIR (incremental: la primera vez tarda, las siguientes segundos).
  2. Si hay un class_name en disco que no está en la caché de clases de la copia, o con -Import,
     reimporta EN LA COPIA (godot --headless --editor --import). Nunca toca game/.godot.
  3. Ejecuta la suite (res://addons/studio_lib/testing/run_headless.gd) o, con -Run, la escena
     principal unos frames (humo) y falla si sale algún ERROR en la consola.
  Lee los scripts tal como están en disco: no sufre L-084 (el editor no recarga lo editado por disco).

.EXAMPLE
  powershell -NoProfile -File tools/godot/run_tests_headless.ps1
  powershell -NoProfile -File tools/godot/run_tests_headless.ps1 -Suite smoke -Verbose
  powershell -NoProfile -File tools/godot/run_tests_headless.ps1 -Test cine -Exclude slow
  powershell -NoProfile -File tools/godot/run_tests_headless.ps1 -Run -Frames 600
  powershell -NoProfile -File tools/godot/run_tests_headless.ps1 -Run -Frames 600 -UserArgs "--cine-force"
  powershell -NoProfile -File tools/godot/run_tests_headless.ps1 -Run -Frames 600 -Cine opening

  -UserArgs "<args>": con -Run, se pasan al juego tras "--" (OS.get_cmdline_user_args()).
  -Cine opening|defeat|victory: atajo de "--cine-force=<tipo>" (T-078c). Tras correr busca "[cine] start <tipo>"
  (falta: TOOL_FAIL, salida 1) y "[cine] end <tipo>" (falta: AVISO). Sin -Frames usa los frames minimos
  medidos por tipo (opening 6500, defeat 120, victory 120; medido: acaban en ~5600-6000, ~50, ~50 frames headless).

  Chequeo de bucles (T-107): antes de todo ejecuta `python tools/pipeline/check_loop_modes.py` (clips de bucle sin
  LOOP_LINEAR = bug T-084). rc!=0 corta con salida 1 y no llega a Godot. -SkipLoopCheck lo salta.
  -LoopCheckScript <ruta.py> sustituye el script (solo para probar el corte).

  Chequeo de copias de datos (T-320, L-011): tras el de bucles y antes de Godot corre
  `python tools/lib/pipeline/check_data_copies.py --quiet` (game/data vs design/). rc!=0 imprime el resumen y
  sale con 1. Sin python real: AVISO y sigue. -SkipDataCheck lo salta; -DataCheckRoot <dir> cambia la raiz
  (con game/ y design/) que revisa, solo para probar la rama de fallo.
  T-166: el script ignora los clips `*_test` (clips de prueba de orox_block.glb); idle/walk/run reales siguen exigiendo bucle.

  Salida: 0 verde, 1 fallos (o errores en el humo), 2 el filtro no casa, 3 fallo de herramienta.
#>
[CmdletBinding()]
param(
  [string]$Suite = "",
  [string]$Test = "",
  [string]$Exclude = "",
  [switch]$Run,
  [int]$Frames = 300,
  [switch]$Import,
  [string]$Godot = $env:GODOT,
  [string]$Slot = "default",
  [switch]$Fresh,
  [string]$UserArgs = "",
  [ValidateSet("", "opening", "defeat", "victory")][string]$Cine = "",
  [switch]$SkipLoopCheck,
  [string]$LoopCheckScript = "",
  [switch]$SkipDataCheck,
  [string]$DataCheckRoot = ""
)
# "Continue": en PowerShell 5.1 el stderr de Godot (WARNING/ERROR) con "Stop" aborta el script.
# Los fallos se deciden por código de salida y por el texto, no por excepciones.
$ErrorActionPreference = "Continue"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$src = Join-Path $repo "game"

# --- Ejecutable (variante _console: stdout y código de salida reales) ---
if (-not $Godot) {
  $pattern = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Packages\GodotEngine.GodotEngine_*\Godot_v*_win64_console.exe"
  $Godot = Get-ChildItem $pattern -ErrorAction SilentlyContinue | Sort-Object FullName -Descending |
    Select-Object -First 1 -ExpandProperty FullName
}
if (-not $Godot -or -not (Test-Path $Godot)) { Write-Host "TOOL_FAIL no encuentro Godot (usa -Godot o `$env:GODOT)"; exit 3 }

# --- Chequeo de bucles (T-107): barato, sin Godot, antes de copiar nada ---
if ($SkipLoopCheck) {
  Write-Host "LOOPCHECK saltado (-SkipLoopCheck)"
} else {
  $loopScript = if ($LoopCheckScript) { $LoopCheckScript } else { Join-Path $repo "tools\pipeline\check_loop_modes.py" }
  # Ignora el alias de la Microsoft Store (WindowsApps\python.exe): no es un Python real.
  $py = (Get-Command python -All -ErrorAction SilentlyContinue | Where-Object { $_.Source -notmatch '\\WindowsApps\\' } |
    Select-Object -First 1 -ExpandProperty Source)
  if (-not $py -or -not (Test-Path $loopScript)) { Write-Host "TOOL_FAIL LOOPCHECK sin python o sin $loopScript"; exit 3 }
  # --root absoluto: el script usa game/assets relativo al cwd y desde otro cwd daria "0 glb revisados" en verde.
  $loopOut = & $py $loopScript --root (Join-Path $src "assets") 2>&1 | ForEach-Object { "$_" }
  $loopRc = $LASTEXITCODE
  $loopOut | Write-Host
  if ($loopRc -ne 0) { Write-Host "LOOPCHECK FAIL rc=$loopRc (clips de bucle sin LOOP_LINEAR; -SkipLoopCheck para saltar)"; exit 1 }
  Write-Host "LOOPCHECK OK rc=0"
}

# --- Copias de datos (T-320, L-011): game/data debe coincidir con design/ ---
if ($SkipDataCheck) {
  Write-Host "DATACHECK saltado (-SkipDataCheck)"
} else {
  $dataScript = Join-Path $repo "tools\lib\pipeline\check_data_copies.py"
  $pyD = (Get-Command python -All -ErrorAction SilentlyContinue | Where-Object { $_.Source -notmatch '\\WindowsApps\\' } |
    Select-Object -First 1 -ExpandProperty Source)
  if (-not $pyD -or -not (Test-Path $dataScript)) {
    Write-Host "AVISO DATACHECK sin python o sin ${dataScript}: no se comprueban las copias de datos"
  } else {
    $dRoot = if ($DataCheckRoot) { $DataCheckRoot } else { $repo }
    $dataOut = & $pyD $dataScript --quiet --root $dRoot 2>&1 | ForEach-Object { "$_" }
    $dataRc = $LASTEXITCODE
    $dataOut | Write-Host
    if ($dataRc -ne 0) { Write-Host "DATACHECK FAIL rc=$dataRc (copias de game/data desfasadas respecto a design/, L-011; -SkipDataCheck para saltar)"; exit 1 }
    Write-Host "DATACHECK OK rc=0"
  }
}

if ($Cine) {
  $UserArgs = ("$UserArgs --cine-force=$Cine").Trim()
  if (-not $PSBoundParameters.ContainsKey("Frames")) { $Frames = @{ opening = 6500; defeat = 120; victory = 120 }[$Cine] }
}
$gameArgs = @($UserArgs -split '\s+' | Where-Object { $_ })

# --- Ranura de copia con cerrojo: dos agentes a la vez no comparten copia ---
$base = Join-Path $env:TEMP "dy_godot_headless"
New-Item -ItemType Directory -Force $base | Out-Null
$lock = $null
foreach ($name in @($Slot, "pid_$PID")) {
  try {
    $lock = [IO.File]::Open((Join-Path $base "$name.lock"), "OpenOrCreate", "ReadWrite", "None")
    $Slot = $name; break
  } catch { $lock = $null }
}
if (-not $lock) { Write-Host "TOOL_FAIL no hay ranura libre en $base"; exit 3 }
$root = Join-Path $base $Slot
$copy = Join-Path $root "game"
$exit = 3
try {
  if ($Fresh -and (Test-Path $root)) { Remove-Item -Recurse -Force $root }
  $t0 = Get-Date
  # .godot/editor y shader_cache son del editor; captures/out pesan y no se leen.
  robocopy $src $copy /MIR /NFL /NDL /NJH /NJS /NP /R:1 /W:1 /XD `
    (Join-Path $src ".godot\editor") (Join-Path $src ".godot\shader_cache") `
    (Join-Path $src "tests\captures") (Join-Path $src "tests\out") | Out-Null
  if ($LASTEXITCODE -ge 8) { Write-Host "TOOL_FAIL robocopy game ($LASTEXITCODE)"; exit 3 }
  foreach ($d in @("data", "narrative")) {
    robocopy (Join-Path $repo "design\$d") (Join-Path $root "design\$d") /MIR /NFL /NDL /NJH /NJS /NP /R:1 /W:1 | Out-Null
  }
  Write-Host ("COPY {0} ({1:N1} s)" -f $copy, ((Get-Date) - $t0).TotalSeconds)

  # --- ¿Hace falta reimportar la copia? (class_name nuevo que la caché no conoce) ---
  $cache = Join-Path $copy ".godot\global_script_class_cache.cfg"
  if (-not $Import) {
    $known = if (Test-Path $cache) { Get-Content $cache -Raw } else { "" }
    $missing = Get-ChildItem $copy -Recurse -Filter *.gd -File |
      Where-Object { $_.FullName -notmatch '\\\.godot\\' } |
      Select-String -Pattern '^class_name\s+(\w+)' |
      Where-Object { $known -notmatch ('&"' + $_.Matches[0].Groups[1].Value + '"') }
    if ($missing) {
      Write-Host ("REIMPORT clases nuevas: " + (($missing | ForEach-Object { $_.Matches[0].Groups[1].Value }) -join ", "))
      $Import = $true
    }
  }
  if ($Import) {
    & $Godot --headless --editor --import --path $copy 2>&1 | Out-Null
    Write-Host "IMPORT hecho en la copia (exit=$LASTEXITCODE)"
  }

  # --- Ejecutar ---
  if ($Run) {
    $out = & $Godot --headless --path $copy --quit-after $Frames $(if ($gameArgs) { @("--") + $gameArgs }) 2>&1 | ForEach-Object { "$_" }
    $out | Write-Host
    $errors = @($out | Where-Object { $_ -match '^(USER )?(SCRIPT )?ERROR|Parse Error|leaked' })
    Write-Host ("RUN frames={0} errores={1} codigo_godot={2}" -f $Frames, $errors.Count, $LASTEXITCODE)
    $exit = if ($errors.Count -gt 0 -or $LASTEXITCODE -ne 0) { 1 } else { 0 }
    if ($Cine) {
      if (-not ($out | Where-Object { $_ -match "\[cine\] start $Cine" })) { Write-Host "TOOL_FAIL falta '[cine] start $Cine' en el log (frames=$Frames)"; $exit = 1 }
      elseif (-not ($out | Where-Object { $_ -match "\[cine\] end $Cine" })) { Write-Host "AVISO falta '[cine] end $Cine' en el log: sube -Frames (=$Frames)" }
    }
  } else {
    $runnerArgs = @()
    if ($Suite) { $runnerArgs += "--suite=$Suite" }
    if ($Test) { $runnerArgs += "--test=$Test" }
    if ($Exclude) { $runnerArgs += "--exclude=$Exclude" }
    if ($VerbosePreference -eq "Continue") { $runnerArgs += "--verbose" }
    & $Godot --headless --path $copy -s res://addons/studio_lib/testing/run_headless.gd -- @runnerArgs 2>&1 |
      ForEach-Object { "$_" } | Write-Host
    $exit = $LASTEXITCODE
    if ($null -eq $exit) { $exit = 3 }
  }
} finally {
  $lock.Close()
}
exit $exit
