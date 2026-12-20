@echo off
rem 윈도우에서 더블클릭: AI 엔진과 ffmpeg를 받고, 프로그램을 dist\LiteUpscaler 폴더로 묶는다.
chcp 65001 >nul
cd /d %~dp0
if not exist engine mkdir engine

if not exist engine\realesrgan-ncnn-vulkan.exe (
  echo [1/3] AI 엔진 받는 중...
  curl -L -o esr.zip https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-windows.zip || goto :fail
  tar -xf esr.zip -C engine || goto :fail
  del esr.zip engine\input*.jpg engine\*.mp4 2>nul
)

if not exist engine\ffmpeg.exe (
  echo [2/3] ffmpeg 받는 중...
  curl -L -o ff.zip https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip || goto :fail
  mkdir ff & tar -xf ff.zip -C ff || goto :fail
  for /d %%d in (ff\ffmpeg-*) do (copy /y %%d\bin\ffmpeg.exe engine\ >nul & copy /y %%d\bin\ffprobe.exe engine\ >nul)
  rmdir /s /q ff & del ff.zip
)

echo [3/3] 프로그램 묶는 중...
python -m pip install -q pillow pyinstaller || goto :fail
python -m PyInstaller --noconfirm --windowed --name LiteUpscaler --add-data "engine;engine" upscaler.py || goto :fail
copy /y THIRD_PARTY.txt dist\LiteUpscaler\ >nul
echo.
echo 완료: dist\LiteUpscaler\LiteUpscaler.exe
pause
exit /b 0

:fail
echo 실패했어요. 위 메시지를 확인해 주세요.
pause
exit /b 1
