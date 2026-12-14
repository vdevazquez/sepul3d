@echo off
setlocal
cd /d "%~dp0"
echo SEPULVEDA - Proyecto de Unreal Engine 5.5
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $m=Get-Content -Raw -LiteralPath 'Sepulveda_UE5.zip.json' | ConvertFrom-Json; $files=@($m.partes.PSObject.Properties | Sort-Object Name); foreach($file in $files){if((Get-FileHash -LiteralPath $file.Name -Algorithm SHA256).Hash -ne $file.Value){throw ('Parte incompleta: '+$file.Name)}}; $dst=Join-Path (Get-Location) 'Sepulveda_UE5.zip'; if(!(Test-Path -LiteralPath $dst)){ $o=[IO.File]::Open($dst,[IO.FileMode]::CreateNew); try{foreach($file in $files){$i=[IO.File]::OpenRead((Resolve-Path -LiteralPath $file.Name).Path); try{$i.CopyTo($o)}finally{$i.Dispose()}}}finally{$o.Dispose()} }; if((Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash -ne $m.sha256){throw 'ZIP no verificado. Conserva la copia previa aparte y vuelve a intentarlo.'}; if(Test-Path -LiteralPath '.\Editor'){Write-Host 'El ZIP esta verificado. La carpeta Editor ya existe y se conserva.'}else{Expand-Archive -LiteralPath $dst -DestinationPath '.\Editor'; Write-Host 'Abre Editor\Sepulveda\Docs\Unreal.md antes de iniciar el editor.'}"
if errorlevel 1 echo Comprueba que has extraido el repositorio completo y que estan todas las partes enumeradas y el archivo de huellas.
pause
