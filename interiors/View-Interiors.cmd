@echo off
setlocal
cd /d "%~dp0"
set "TEMP=%CD%\temp"
set "TMP=%TEMP%"
set "OPTIX_CACHE_PATH=%TEMP%"
echo 1 Lobby
echo 2 Ground
echo 3 Typical
echo 4 Ninth
echo 5 Proposed
echo 6 Office 01
echo 7 Office 02
echo 8 Office 03
echo 9 Office 04
choice /c 123456789 /m "Choose scene. Open the 72 West tab in Blender's sidebar"
set choiceIndex=%errorlevel%
setlocal EnableDelayedExpansion
set count=0
for %%g in (lobby ground-floor typical-floor ninth-floor proposed-full-floor office-01 office-02 office-03 office-04) do (
 set /a count+=1
 if !count!==%choiceIndex% "E:\blender\blender.exe" --factory-startup "blender\%%g.blend" -P scripts\inspect_assets.py
)
