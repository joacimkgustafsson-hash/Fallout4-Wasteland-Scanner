@echo off
title Startar Pip-Boy Radar + Fallout 4 (F4SE)

:: Starta Pip-Boy Radar i bakgrunden om den inte redan körs på port 8080
netstat -ano | findstr ":8080 " | findstr "LISTENING" >nul 2>&1
if %errorlevel% neq 0 (
    echo Startar Pip-Boy 3000 Collectible Radar i bakgrunden...
    start "" pythonw.exe "c:\Projekt\Fallout4AI\pipboy_radar.py"
) else (
    echo Pip-Boy Radar ar redan igang pa port 8080!
)

:: Starta Fallout 4 via F4SE
echo Startar Fallout 4 (f4se_loader.exe)...
cd /d "c:\Program Files (x86)\Steam\steamapps\common\Fallout 4"
start "" "c:\Program Files (x86)\Steam\steamapps\common\Fallout 4\f4se_loader.exe"

