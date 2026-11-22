@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
title GOKBORU AI - Otomatik Kurulum ve Canli Izleme Paneli
cd /d "%~dp0"

:: Windows / Kurumsal Proxy engellerini (407 Proxy Authentication) asmak icin ortam degiskenleri
set "HTTP_PROXY="
set "HTTPS_PROXY="
set "ALL_PROXY="
set "http_proxy="
set "https_proxy="
set "all_proxy="
set "NO_PROXY=*"
set "no_proxy=*"

set "PYTHON_CMD="
where python >nul 2>&1
if %errorlevel%==0 (
    python --version >nul 2>&1
    if !errorlevel!==0 set "PYTHON_CMD=python"
)

if not defined PYTHON_CMD (
    where py >nul 2>&1
    if !errorlevel!==0 (
        py -3 --version >nul 2>&1
        if !errorlevel!==0 set "PYTHON_CMD=py -3"
    )
)

if not defined PYTHON_CMD (
    echo ========================================================================
    echo   [HATA] Bu bilgisayarda Python 3 bulunamadi!
    echo ========================================================================
    echo.
    where winget >nul 2>&1
    if !errorlevel!==0 (
        choice /c EH /n /m "  Python 3.12 winget ile otomatik kurulsun mu? [E] Evet / [H] Hayir: "
        if !errorlevel!==1 (
            echo [BILGI] Python 3.12 kuruluyor...
            winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
            echo.
            echo [BILGI] Kurulum tamamlandi. Lutfen bu pencereyi kapatip dosyayi yeniden calistirin.
            pause
            exit /b 0
        )
    )
    echo   Lutfen https://www.python.org/downloads/ adresinden Python 3.10+ kurun
    echo   ve kurulum sirasinda "Add Python to PATH" secenegini isaretleyin.
    echo.
    pause
    exit /b 1
)

%PYTHON_CMD% launcher.py %*
set "EXIT_CODE=%errorlevel%"

if not "%EXIT_CODE%"=="0" (
    echo.
    echo [BILGI] Uygulama hata kodu %EXIT_CODE% ile sonlandi.
    pause
)
exit /b %EXIT_CODE%
