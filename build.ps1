param([ValidateSet('All','Probe','Model','Web','Previews','Final','Check')][string]$Stage='All')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$blender=(Get-ChildItem -LiteralPath E:\blender -Filter blender.exe -File -Recurse | Select-Object -First 1).FullName
if(!$blender){throw 'Blender not found on E'}
foreach($d in 'temp','reports','blender','specifications','textures/master','textures/web','exports/lod','renders/comparisons','renders/previews','renders/final'){
 New-Item -ItemType Directory -Path $d -Force | Out-Null
}
$env:OPTIX_CACHE_PATH=$env:CUDA_CACHE_PATH=$env:TEMP=$env:TMP="$PSScriptRoot\temp"
function Invoke-WestBlender([string]$Script,[string[]]$Options=@()){
 & $blender -b --factory-startup --python-exit-code 1 -P "scripts/$Script.py" -- @Options
 if($LASTEXITCODE -ne 0){throw "Blender failed in $Script"}
}
function Invoke-WestPython([string]$Script){
 & python "scripts/$Script.py"
 if($LASTEXITCODE -ne 0){throw "Python failed in $Script"}
}
if($Stage -in 'All','Probe'){
 nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv | Set-Content reports/device.csv
 Invoke-WestBlender 'validation/probe'
}
if($Stage -in 'All','Model','Web'){
 Invoke-WestPython 'materials/maps'
}
if($Stage -in 'All','Model'){
 Invoke-WestBlender 'generate_building'
 Invoke-WestBlender 'validation/master'
}
if($Stage -eq 'All' -and (Test-Path reports/timings.csv)){Clear-Content reports/timings.csv}
if($Stage -in 'Previews','All'){
 Invoke-WestBlender 'render_previews' @('preview','inspect')
 Invoke-WestPython 'validation/compare'
}
if($Stage -in 'All','Final'){Invoke-WestBlender 'render_previews' @('final')}
if($Stage -in 'All','Web'){
 Invoke-WestBlender 'generate_building' @('web')
 Invoke-WestPython 'validation/check_glb'
}
if($Stage -eq 'Check'){
 Invoke-WestBlender 'validation/master'
 Invoke-WestPython 'validation/check_glb'
 Invoke-WestPython 'validation/compare'
}
