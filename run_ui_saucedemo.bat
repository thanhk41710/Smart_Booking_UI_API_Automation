@echo off
cd /d "%~dp0"
.\.venv\Scripts\pytest.exe tests/test_ui_saucedemo.py -v
pause
