param([ValidateSet('Final','Preview','Plates','Verify','Web')][string]$Stage='Final')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$blender=(Get-ChildItem -LiteralPath E:\blender -Filter blender.exe -File -Recurse | Select-Object -First 1).FullName
if(!$blender){throw 'Blender was not found'}
foreach($d in 'temp/v2','reports','blender','renders/v2/studies','exports'){New-Item -ItemType Directory -Path $d -Force | Out-Null}
$env:OPTIX_CACHE_PATH=$env:CUDA_CACHE_PATH=$env:TEMP=$env:TMP="$PSScriptRoot\temp\v2"
if($Stage -in 'Final','Preview'){
 $tag=if($Stage -eq 'Final'){'final'}else{'current'}
 & $blender -b --factory-startup --python-exit-code 1 -P scripts/v2/build.py -- $tag night day facade glass entrance front
 if($LASTEXITCODE){throw 'Generation failed'}
}
if($Stage -in 'Final','Plates'){
 & python scripts/v2/plates.py
 if($LASTEXITCODE){throw 'Comparison sheets failed'}
}
if($Stage -in 'Final','Verify'){
 & $blender -b --factory-startup --python-exit-code 1 -P scripts/v2/verify.py
 if($LASTEXITCODE){throw 'Saved scene verification failed'}
}
if($Stage -eq 'Web'){
 & $blender -b --factory-startup --python-exit-code 1 -P scripts/v2/build.py -- web
 if($LASTEXITCODE){throw 'Web export failed'}
 & python scripts/v2/glb_test.py
 if($LASTEXITCODE){throw 'Web validation failed'}
}

