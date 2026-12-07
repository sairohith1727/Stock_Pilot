@echo off
title StockPilot - Inventory Manager
cd /d "%~dp0"
python main.py
if errorlevel 1 (
    echo.
    echo Could not start StockPilot.
    echo Please install Python 3 and make sure "Add Python to PATH" is selected.
    pause
)
