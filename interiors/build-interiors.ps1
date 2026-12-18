param([string[]]$Names=@('lobby','office-03','office-01','office-02','office-04','ground-floor','typical-floor','ninth-floor','proposed-full-floor'),[switch]$ModelsOnly,[switch]$Resume)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
 $env:TEMP="$PSScriptRoot\temp"
 $env:TMP=$env:TEMP
 $env:OPTIX_CACHE_PATH=$env:TEMP
 $env:PYTHONDONTWRITEBYTECODE='1'
 function Invoke-PythonStep([string]$File) {
   & python "scripts/$File.py" @Names
   if($LASTEXITCODE){throw "$File failed"}
 }
 function Invoke-BlenderStep([string]$Stage) {
   & 'E:\blender\blender.exe' -b -t 6 --factory-startup --python-exit-code 1 -P scripts/engine.py -- $Stage @Names
   if($LASTEXITCODE){throw "Blender failed during $Stage"}
 }
 Invoke-PythonStep inventory
 if(!$Resume){
   Invoke-PythonStep plans
   Invoke-BlenderStep models
   Invoke-PythonStep surfaces
 }
 Invoke-BlenderStep verify
 if(!$ModelsOnly){
   if($Resume){ Invoke-BlenderStep plates }
   else { Invoke-BlenderStep refresh }
 }
 Invoke-PythonStep inventory
 Invoke-PythonStep manifest
} finally {Pop-Location}
