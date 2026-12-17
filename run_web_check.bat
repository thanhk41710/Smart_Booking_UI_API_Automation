@echo off
cd /d "%~dp0"
set /p TARGET_URL="Nhap URL can kiem tra (vd https://www.saucedemo.com): "
.\.venv\Scripts\pytest.exe tests/test_generic_website.py -v -s
pause
