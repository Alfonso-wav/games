# Compila el fork NVIDIA-RTX/godot (commit 49a825d) para Windows x64, Vulkan, editor.
# Uso: powershell -File build_godot_rtx.ps1 [-Lab C:\ruta\rtx_lab] [-Jobs 12]
param([string]$Lab = "$env:USERPROFILE\rtx_lab", [int]$Jobs = 12)
$ErrorActionPreference = "Continue"  # scons escribe avisos (msgfmt) por stderr; con Stop abortaba
Set-Location "$Lab\src\godot"
& "$Lab\venv\scons\Scripts\scons.exe" platform=windows target=editor arch=x86_64 `
  d3d12=no angle=no accesskit=no use_streamline=yes tests=no "-j$Jobs" 2>&1 |
  Tee-Object -FilePath "$Lab\scripts\build_$(Get-Date -Format yyyyMMdd_HHmm).log"
