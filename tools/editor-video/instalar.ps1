# Kit de edición de video con IA (según el post de @shwetacreates)
# Uso: PowerShell como administrador ->
#   Set-ExecutionPolicy -Scope Process Bypass; .\instalar.ps1
# Instala en Windows 10/11 con winget + un entorno Python aislado.

$ErrorActionPreference = "Stop"
$kit = "$env:USERPROFILE\editor-video"

Write-Host "== 1/3 Programas (winget) ==" -ForegroundColor Cyan
$apps = @(
  "Git.Git",               # control de versiones
  "Python.Python.3.11",    # 3.11: compatible con whisperX/demucs
  "OpenJS.NodeJS.LTS",     # para Remotion / HyperFrames
  "Gyan.FFmpeg",           # cortar, convertir, normalizar audio
  "OBSProject.OBSStudio",  # etapa 1: grabar
  "Meltytech.Shotcut"      # etapa 9: editor gratuito
)
foreach ($a in $apps) {
  winget install --id $a -e --accept-source-agreements --accept-package-agreements
}
# refrescar PATH en esta sesión
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")

Write-Host "== 2/3 Herramientas Python (entorno aislado en $kit\venv) ==" -ForegroundColor Cyan
New-Item -ItemType Directory -Force $kit | Out-Null
py -3.11 -m venv "$kit\venv"
& "$kit\venv\Scripts\python.exe" -m pip install --upgrade pip
& "$kit\venv\Scripts\pip.exe" install `
  openai-whisper `
  auto-editor `
  demucs `
  "rembg[cpu,cli]" `
  manim
# whisperX (subtítulos palabra por palabra). Pesado: arrastra PyTorch.
& "$kit\venv\Scripts\pip.exe" install whisperx

Write-Host "== 3/3 Remotion (plantilla de motion graphics) ==" -ForegroundColor Cyan
Write-Host "Cuando quieras un proyecto:  npx create-video@latest"

Write-Host ""
Write-Host "LISTO. Activa el entorno con:" -ForegroundColor Green
Write-Host "  $kit\venv\Scripts\Activate.ps1"
Write-Host "Manual (no hay paquete winget):"
Write-Host "  Real-ESRGAN: https://github.com/xinntao/Real-ESRGAN/releases (zip realesrgan-ncnn-vulkan ...-windows)"
Write-Host "  OpenCut (editor web): https://github.com/OpenCut-app/OpenCut"
