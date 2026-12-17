@echo off
cd /d "%%~dp0"
.\.venv\Scripts\pytest.exe -n auto --reruns 1 -v
pause
