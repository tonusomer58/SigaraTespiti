@echo off
title GOKBORU AI - Web & Mobil Canli Izleme Paneli
cd /d "%~dp0"
set PYTHONUNBUFFERED=1
set OPENCV_FFMPEG_CAPTURE_OPTIONS=rtsp_transport;tcp|fflags;nobuffer|flags;low_delay|timeout;4000000

netstat -ano | findstr ":8000 " | findstr "LISTENING" >nul
if %errorlevel%==0 (
    echo [BILGI] GOKBORU Paneli zaten 8000 portunda calisiyor.
    choice /c YA /n /t 4 /d Y /m " [Y] Eski sunucuyu kapatip optimize surumu baslat (4sn varsayilan) | [A] Yalnizca tarayiciyi ac: "
    if errorlevel 2 (
        start "" "http://localhost:8000"
        exit /b 0
    )
    for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":8000 " ^| findstr "LISTENING"') do (
        echo [TEMIZLIK] Eski PID %%p kapatiliyor...
        taskkill /F /PID %%p >nul 2>&1
    )
    timeout /t 1 >nul
)

echo ========================================================================
echo   GOKBORU AI OPTIMIZE PANEL BASLATILIYOR (http://localhost:8000)
echo   Kapatmak icin bu pencereyi kapatin veya Ctrl+C basin.
echo ========================================================================
start "" cmd /c "timeout /t 4 >nul && start http://localhost:8000"
python -u gokboru_panel.py --port 8000
pause
