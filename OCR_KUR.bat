@echo off
cd /d "%~dp0"
echo Turkce Dublaj v3 - ekran alintisi (OCR) ve sistem paketleri
echo.
echo [1/2] Yeni paketler kuruluyor (Pillow, Windows OCR, GPU okuyucu)...
venv\Scripts\python.exe -m pip install pillow nvidia-ml-py
venv\Scripts\python.exe -m pip install winsdk || venv\Scripts\python.exe -m pip install winrt-runtime winrt-Windows.Media.Ocr winrt-Windows.Globalization winrt-Windows.Graphics.Imaging winrt-Windows.Storage.Streams winrt-Windows.Foundation winrt-Windows.Foundation.Collections
echo.
echo [2/2] Windows OCR dilleri (Ingilizce, Turkce, Ibranice) ekleniyor. Yonetici izni sorulacak, EVET de.
powershell -NoProfile -Command "Start-Process powershell -Verb RunAs -Wait -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File %~dp0ocr_dil.ps1'"
echo.
echo TAMAM. Programi kapatip yeniden ac. Tarayicinin eklentiler sayfasinda eklentiyi yenile.
pause
