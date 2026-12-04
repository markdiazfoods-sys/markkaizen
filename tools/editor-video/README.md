# Kit de edición de video con IA

Basado en el post de Instagram de @shwetacreates (2026-12-02): flujo de 10 etapas,
de material en bruto a reel terminado, con herramientas gratuitas de GitHub que
Claude Code puede ejecutar.

## Instalar (Windows)

PowerShell **como administrador**, en esta carpeta:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\instalar.ps1
```

## Qué instala, por etapa

| Etapa | Herramienta | Cómo |
|---|---|---|
| 1 Grabar | OBS Studio | winget |
| 2 Transcribir | Whisper, whisperX | pip (venv) |
| 3 Cortar | ffmpeg, auto-editor | winget / pip |
| 4 Audio | Demucs, ffmpeg loudnorm -14 LUFS | pip / winget |
| 5 Subtítulos palabra a palabra | whisperX | pip |
| 6 Motion | Remotion (`npx create-video@latest`), Manim | npm / pip |
| 7 FX visual | rembg (quitar fondo); Real-ESRGAN (manual) | pip / zip |
| 8 Reutilizar en shorts | ffmpeg + auto-editor | — |
| 9 Editores gratis | Shotcut; OpenCut (web, manual) | winget |

El post menciona 34 repos; la lista completa solo la manda por DM a quien comenta "EDITOR".
Aquí están los que nombra en el texto.

## Comandos rápidos (con el venv activado)

```powershell
# quitar silencios
auto-editor video.mp4 --margin 0.2sec
# transcribir a subtítulos .srt
whisper video.mp4 --model small --language Spanish --output_format srt
# subtítulos palabra por palabra
whisperx video.mp4 --model small --language es --highlight_words True --output_format srt
# separar voz de música
demucs --two-stems=vocals audio.wav
# normalizar audio a -14 LUFS (Instagram/YouTube)
ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v copy out.mp4
# quitar fondo de una imagen
rembg i foto.jpg foto_sin_fondo.png
# vertical 9:16 para reels
ffmpeg -i in.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy reel.mp4
```

Notas: whisperX descarga PyTorch (varios GB). Con GPU NVIDIA conviene instalar
la versión CUDA de PyTorch; sin GPU funciona en CPU, más lento.
