@echo off
cd /d "%~dp0"
where node >nul || (echo Install Node 24 and retry. & pause & exit /b 1)
if not exist node_modules\next\dist\bin\next (echo Run npm ci first. & pause & exit /b 1)
node tools\launch.cjs
if errorlevel 1 pause
