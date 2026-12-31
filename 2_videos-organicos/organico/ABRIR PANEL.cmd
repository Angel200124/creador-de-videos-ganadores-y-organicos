@echo off
chcp 65001 >nul
title Panel TU MARCA
cd /d "%~dp0"
python -X utf8 panel\servidor.py
if errorlevel 1 pause
