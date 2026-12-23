@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Copy the server files into the configured Irodori-TTS V5 root folder.
    pause
    exit /b 1
)
if not exist "irodori_tts\inference_runtime.py" (
    echo The Irodori-TTS V5 runtime is missing from this folder.
    pause
    exit /b 1
)
set "MIRAI_IRODORI_PRELOAD=true"
set "MIRAI_IRODORI_HF_CHECKPOINT=dena-ai/Irodori-TTS-v5-Small-PDD-4step"
set "MIRAI_IRODORI_REVISION=a18e2a2f21398e3b870af86110804d551a6d216c"
echo Starting MiRaiHead V5 PDD 4-step server...
".venv\Scripts\python.exe" -u mirai_server.py
set "rc=%errorlevel%"
if not "%rc%"=="0" pause
exit /b %rc%
