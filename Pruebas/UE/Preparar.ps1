param(
    [string] $Motor = "C:\Program Files\Epic Games\UE_5.5",
    [switch] $Empaquetar,
    [switch] $OmitirEditor,
    [switch] $Pruebas
)
$ErrorActionPreference = 'Stop'
$Raiz = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$Proyecto = Join-Path $Raiz 'Sepulveda.uproject'
$Build = Join-Path $Motor 'Engine\Build\BatchFiles\Build.bat'
$UAT = Join-Path $Motor 'Engine\Build\BatchFiles\RunUAT.bat'
$Editor = Join-Path $Motor 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$PythonUE = Join-Path $Raiz 'Content\Python\crear_mapas.py'
foreach ($Ruta in @($Proyecto,$Build,$Editor,$UAT,$PythonUE)) {
    if (-not (Test-Path -LiteralPath $Ruta)) { throw "No se encuentra $Ruta" }
}
& $Build SepulvedaEditor Win64 Development "-Project=$Proyecto" -WaitMutex -NoHotReloadFromIDE
if ($LASTEXITCODE -ne 0) { throw 'Fallo en UnrealBuildTool' }
if (-not $OmitirEditor) {
    & $Editor $Proyecto "-ExecutePythonScript=$PythonUE" -unattended -nosplash -nop4 -NoSound -stdout
    if ($LASTEXITCODE -ne 0) { throw 'El editor no ha podido generar los paquetes' }
    foreach ($Fichero in @('Materiales\M_Ensayo.uasset','Materiales\M_Maqueta.uasset','Puesta\BP_Elvira.uasset','Mapas\L_Referencia.umap','Mapas\L_Recursos.umap','Mapas\L_Vacio.umap','Mapas\L_Subida.umap','Mapas\L_PasoLab.umap')) {
        if (-not (Test-Path -LiteralPath (Join-Path $Raiz "Content\$Fichero"))) { throw "Falta $Fichero" }
    }
}
if ($Pruebas) {
    $Sello = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
    $Informes = Join-Path $Raiz "Saved\InformesUE\$Sello"
    & $Editor $Proyecto '-ExecCmds=Automation RunTests Sepulveda' '-TestExit=Automation Test Queue Empty' "-ReportExportPath=$Informes" -unattended -nop4 -NullRHI -NoSound -stdout
    if ($LASTEXITCODE -ne 0) { throw 'Fallaron las pruebas automatizadas UE' }
    $Indice = Join-Path $Informes 'index.json'
    if (-not (Test-Path -LiteralPath $Indice)) { throw 'No se ha exportado el informe de pruebas UE' }
    $Informe = Get-Content -LiteralPath $Indice -Raw -Encoding UTF8 | ConvertFrom-Json
    $Exitos = [int]$Informe.succeeded + [int]$Informe.succeededWithWarnings
    if ([int]$Informe.failed -gt 0 -or $Exitos -lt 5) {
        throw "Se esperaban al menos cinco pruebas superadas y ninguna fallida. Comprueba $Indice"
    }
    Write-Output "Pruebas superadas $Exitos. Informe $Indice"
}
if ($Empaquetar) {
    $Salida = Join-Path $Raiz 'Entregas\Win64'
    $Mapas = '/Engine/Maps/Entry'
    if (-not $OmitirEditor) {
        $Mapas += '+/Game/Mapas/L_Referencia+/Game/Mapas/L_PasoLab+/Game/Mapas/L_Subida+/Game/Mapas/L_Recursos+/Game/Mapas/L_Vacio'
    }
    & $UAT BuildCookRun "-project=$Proyecto" -noP4 -platform=Win64 -clientconfig=Development -build -cook "-map=$Mapas" -stage -pak -archive "-archivedirectory=$Salida" -utf8output
    if ($LASTEXITCODE -ne 0) { throw 'Falló BuildCookRun' }
}
