@echo off
title Vi Sinh Vien - Web Quan Ly Chi Tieu
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [Lan dau chay] Dang tao moi truong ao .venv va cai dat thu vien Flask...
    python -m venv .venv
    ".\.venv\Scripts\pip.exe" install -r requirements.txt
)

echo ==================================================
echo   Dang khoi dong Web Quan Ly Chi Tieu...
echo   Dia chi: http://127.0.0.1:5000
echo   Tai khoan mau: sinhvien / 123456
echo   (Giu cua so nay mo khi dang dung web)
echo ==================================================
start "" http://127.0.0.1:5000
".\.venv\Scripts\python.exe" app.py
pause
