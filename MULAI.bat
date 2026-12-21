@echo off
setlocal
cd /d "%~dp0"
title Sumbu - Aljabar Linear
echo SUMBU - Aljabar Linear
echo Aplikasi hanya berjalan di komputer ini. Biarkan jendela ini terbuka.
echo.
if not exist "app.py" goto folder
if not exist "requirements.txt" goto folder
if exist ".venv\Scripts\python.exe" goto packages
echo [1/3] Mencari Python...
py -3.12 -c "import sys" >nul 2>&1
if not errorlevel 1 (
  py -3.12 -m venv .venv
  goto packages
)
py -3 -c "import sys; assert sys.version_info >= (3,11)" >nul 2>&1
if not errorlevel 1 (
  py -3 -m venv .venv
  goto packages
)
python -c "import sys; assert sys.version_info >= (3,11)" >nul 2>&1
if errorlevel 1 goto nopy
python -m venv .venv
:packages
if not exist ".venv\Scripts\python.exe" goto fail
echo [2/3] Memeriksa paket Python...
".venv\Scripts\python.exe" -c "import streamlit,numpy,plotly,PIL; from importlib.metadata import version; from packaging.requirements import Requirement; assert all(version(r.name) in r.specifier for r in map(Requirement,open('requirements.txt').read().splitlines()))" >nul 2>&1
if not errorlevel 1 goto start
echo Unduhan pertama membutuhkan internet. Tunggu sampai selesai.
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto fail
:start
echo [3/3] Membuka Sumbu di browser. Tekan Ctrl+C untuk berhenti.
".venv\Scripts\python.exe" local.py
if errorlevel 1 goto fail
exit /b 0
:nopy
echo Python belum tersedia. Pasang Python Install Manager dari python.org/downloads/
echo Lalu jalankan pymanager install 3.12 di PowerShell dan buka kembali MULAI.bat.
pause
exit /b 1
:folder
echo Ekstrak semua isi ZIP dahulu. Pastikan semua file masih dalam satu folder.
pause
exit /b 1
:fail
echo Baca pesan di atas. Periksa koneksi, versi Python dan isi folder proyek.
echo Petunjuk lengkap tersedia di BACA-DULU.txt.
pause
exit /b 1
