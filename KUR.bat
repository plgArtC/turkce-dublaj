@echo off
chcp 65001 >nul
title Turkce Dublaj - Kurulum / Guncelleme
cd /d "%~dp0"
echo.
echo  === Turkce Dublaj kuruluyor ===
echo.
where py >nul 2>nul
if errorlevel 1 (
  echo Python bulunamadi, kuruluyor...
  winget install -e --id Python.Python.3.11 --scope user --accept-package-agreements --accept-source-agreements
  set "PATH=%LOCALAPPDATA%\Programs\Python\Launcher;%PATH%"
)
py -3.11 --version >nul 2>nul
if errorlevel 1 (
  winget install -e --id Python.Python.3.11 --scope user --accept-package-agreements --accept-source-agreements
)
if not exist venv (
  py -3.11 -m venv venv
)
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo  Paket kurulumunda hata oldu. Bu pencerenin ekran goruntusunu Claude'a at.
  pause
  exit /b 1
)
echo.
echo  Ses tanima modeli indiriliyor (yaklasik 1.6 GB, bir kerelik)...
python -c "from faster_whisper import download_model; download_model('large-v3-turbo')"
echo.
echo  Masaustu kisayolu olusturuluyor...
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\Ibranice Turkce Ogren Dublaj.lnk');$s.TargetPath='%~dp0venv\Scripts\pythonw.exe';$s.Arguments='\"%~dp0dublaj.py\"';$s.WorkingDirectory='%~dp0';$s.IconLocation='%SystemRoot%\System32\SHELL32.dll,168';$s.Save()"
echo.
echo  === KURULUM TAMAM ===  Masaustundeki "Turkce Dublaj" ile ac.
pause
