param(
    [string] $Motor = "C:\Program Files\Epic Games\UE_5.5",
    [switch] $Empaquetar,
    [switch] $OmitirEditor,
    [switch] $Pruebas,
    [int] $SeriePruebas = 0,
    [switch] $VerificarDatos
)
$ErrorActionPreference = 'Stop'
$Raiz = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
$Proyecto = Join-Path $Raiz 'Sepulveda.uproject'
# Es posible verificar una descarga sin disponer de Unreal ni del compilador.
$Datos = Join-Path $Raiz 'Content\Datos'
$Esperados = [ordered]@{
    Maqueta='SPL1'; Borde='BOR1'; Camaras='CAM1'; Ensayos='VIS1'
    Fauna='FAU1'; Figuras='FIG1'; Hilos='HIL1'; Movimientos='ANM1'
    Puntos='PUN2'; Recorte='REC1'; Suelo2025='LDR1'
}
# Las once cabeceras incluyen piezas opcionales y controles de laboratorio.
# La apertura ordinaria solo se detiene si falta algo que usa ACalle al arrancar.
$Necesarios = @('Maqueta','Borde','Suelo2025','Recorte','Ensayos','Figuras','Movimientos')
$Tablas = @('Sustituidas','mision','voces','lugares','control','EjesOSM','PasoAzogue','firmes',
            'objetos_pnoa','cotasVuelo','mobiliario_museo','mobiliario_trigo','mobiliario_lotes')
$Problemas = @()
$SinBase = $false
$Huellas = @{}
$IndiceZip = Join-Path $Raiz 'CONTENIDO.sha256'
$IndicePruebas = Join-Path $PSScriptRoot 'resultados.txt'
$IndiceDatos = if (Test-Path -LiteralPath $IndiceZip -PathType Leaf) { $IndiceZip } else { $IndicePruebas }
if (Test-Path -LiteralPath $IndiceDatos -PathType Leaf) {
    foreach ($Linea in (Get-Content -LiteralPath $IndiceDatos -Encoding UTF8)) {
        if ($Linea -match '^([0-9a-f]{64}) +(?:Content/Datos/)?([a-z0-9_]+\.(?:spl|json))$') {
            $Huellas[$Matches[2]] = $Matches[1]
        }
    }
} else {
    $Problemas += 'Falta CONTENIDO.sha256 o Pruebas\UE\resultados.txt para cotejar la entrega'
}
foreach ($Nombre in $Tablas) {
    $Tabla = Join-Path $Datos "$Nombre.json"
    if (-not (Test-Path -LiteralPath $Tabla -PathType Leaf)) {
        $Problemas += "Falta $Nombre.json"
        $SinBase = $true
        continue
    }
    try {
        $Contenido = Get-Content -LiteralPath $Tabla -Raw -Encoding UTF8
        if ([string]::IsNullOrWhiteSpace($Contenido) -or $Contenido -notmatch '^\s*[\[\{]') { throw 'Raiz JSON vacia' }
        $null = $Contenido | ConvertFrom-Json -ErrorAction Stop
    } catch {
        $Problemas += "No se puede leer $Nombre.json"
        $SinBase = $true
        continue
    }
    if ((Get-FileHash -LiteralPath $Tabla -Algorithm SHA256).Hash -ne $Huellas["$Nombre.json"]) {
        $Problemas += "SHA-256 de $Nombre.json distinto del registro"
    }
}
foreach ($Nombre in $Esperados.Keys) {
    $Binario = Join-Path $Datos "$Nombre.spl"
    if (-not (Test-Path -LiteralPath $Binario -PathType Leaf)) {
        $Problemas += "Falta $Nombre.spl"
        if ($Nombre -in $Necesarios) { $SinBase = $true }
        continue
    }
    $Archivo = [System.IO.File]::OpenRead($Binario)
    try {
        $Marca = New-Object byte[] 4
        $Cantidad = $Archivo.Read($Marca,0,4)
        $Cabecera = [System.Text.Encoding]::ASCII.GetString($Marca)
        $Compatible = $Nombre -eq 'Puntos' -and $Cabecera -ceq 'PUN1'
        if ($Cantidad -ne 4 -or $Archivo.Length -lt 16 -or ($Cabecera -cne $Esperados[$Nombre] -and -not $Compatible)) {
            $Problemas += "Cabecera de $Nombre.spl irreconocible"
            if ($Nombre -in $Necesarios) { $SinBase = $true }
            continue
        }
    } finally { $Archivo.Dispose() }
    if ((Get-FileHash -LiteralPath $Binario -Algorithm SHA256).Hash -ne $Huellas["$Nombre.spl"]) {
        $Problemas += "SHA-256 de $Nombre.spl distinto del registro"
        if ($Nombre -in $Necesarios -and $Huellas.ContainsKey("$Nombre.spl")) { $SinBase = $true }
    }
}
$Historia = Join-Path $Raiz 'Content\Historia'
$Procedencia = Join-Path $Historia 'Procedencia.json'
if (Test-Path -LiteralPath $Procedencia -PathType Leaf) {
    $Historial = Get-Content -LiteralPath $Procedencia -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($Folio in @('07r','11r','20v')) {
        $Ficha = @($Historial.folios | Where-Object { $_.folio -ceq $Folio })
        $Fichero = "Ms158_$Folio.jpg"
        $Jpeg = Join-Path $Historia $Fichero
        if (-not (Test-Path -LiteralPath $Jpeg -PathType Leaf)) {
            $Problemas += "Falta $Fichero"
        } elseif ($Ficha.Count -ne 1 -or $Ficha[0].archivo -cne $Fichero -or
                  (Get-FileHash -LiteralPath $Jpeg -Algorithm SHA256).Hash -ne $Ficha[0].sha256) {
            $Problemas += "SHA-256 de $Fichero distinto del registro"
        }
    }
} else {
    $Problemas += 'Falta Content\Historia\Procedencia.json'
}
if ($Problemas.Count -gt 0) {
    $Aviso = ($Problemas -join [Environment]::NewLine) + [Environment]::NewLine +
        'En la copia de GitHub, desde la raiz, usa python Herramientas/restaurar.py --unreal o Unreal\Reunir.cmd para preparar Unreal\Editor. En el proyecto completo revisa Content\Datos y Content\Historia.'
    if ($VerificarDatos -or $SinBase) { throw $Aviso }
    Write-Warning $Aviso
} else {
    Write-Output "$($Esperados.Count) cabeceras SPL, $($Tablas.Count) tablas y tres folios verificados. $($Esperados.Count + $Tablas.Count + 3) sumas SHA-256 cotejadas."
}
if ($VerificarDatos) { return }

$Build = Join-Path $Motor 'Engine\Build\BatchFiles\Build.bat'
$UAT = Join-Path $Motor 'Engine\Build\BatchFiles\RunUAT.bat'
$Editor = Join-Path $Motor 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$PythonUE = Join-Path $Raiz 'Content\Python\crear_mapas.py'
$Requeridos = @($Proyecto,$Build)
if (-not $OmitirEditor -or $Pruebas) { $Requeridos += $Editor }
if (-not $OmitirEditor) { $Requeridos += $PythonUE }
if ($Empaquetar) { $Requeridos += $UAT }
foreach ($Ruta in $Requeridos) {
    if (-not (Test-Path -LiteralPath $Ruta -PathType Leaf)) { throw "No se encuentra $Ruta" }
}
& $Build SepulvedaEditor Win64 Development "-Project=$Proyecto" -WaitMutex -NoHotReloadFromIDE
if ($LASTEXITCODE -ne 0) { throw 'Fallo en UnrealBuildTool' }
if (-not $OmitirEditor) {
    & $Editor $Proyecto "-ExecutePythonScript=$PythonUE" -unattended -nosplash -nop4 -NoSound -stdout
    if ($LASTEXITCODE -ne 0) { throw 'El editor no ha podido generar los paquetes' }
    foreach ($Fichero in @('Materiales\M_Ensayo.uasset','Materiales\M_Maqueta.uasset','Puesta\BP_Elvira.uasset','Puesta\BP_SepulvedaMode.uasset','Mapas\L_Referencia.umap','Mapas\L_Recursos.umap','Mapas\L_Vacio.umap','Mapas\L_Subida.umap','Mapas\L_PasoLab.umap')) {
        if (-not (Test-Path -LiteralPath (Join-Path $Raiz "Content\$Fichero"))) { throw "Falta $Fichero" }
    }
}
if ($Pruebas) {
    $Sello = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
    if ($SeriePruebas -gt 0) { $Sello = [string]$SeriePruebas }
    $Informes = Join-Path $Raiz "Saved\InformesUE\$Sello"
    if (Test-Path -LiteralPath $Informes) { throw "Ya existe un informe en $Informes" }
    & $Editor $Proyecto '-ExecCmds=Automation RunTests Sepulveda' '-TestExit=Automation Test Queue Empty' "-ReportExportPath=$Informes" -unattended -nop4 -NullRHI -NoSound -stdout
    if ($LASTEXITCODE -ne 0) { throw 'Fallaron las pruebas automatizadas UE' }
    $Indice = Join-Path $Informes 'index.json'
    if (-not (Test-Path -LiteralPath $Indice)) { throw 'No se ha exportado el informe de pruebas UE' }
    $Informe = Get-Content -LiteralPath $Indice -Raw -Encoding UTF8 | ConvertFrom-Json
    $Exitos = [int]$Informe.succeeded + [int]$Informe.succeededWithWarnings
    if ([int]$Informe.failed -gt 0 -or $Exitos -lt 8) {
        throw "Se esperaban al menos ocho pruebas superadas y ninguna fallida. Comprueba $Indice"
    }
    Write-Output "Pruebas superadas $Exitos. Informe $Indice"
}
if ($Empaquetar) {
    # Una salida anterior no puede acreditar que UAT haya escrito el nuevo cliente.
    $Sello = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
    $Salida = Join-Path $Raiz "Entregas\Win64\$Sello"
    if (Test-Path -LiteralPath $Salida) { throw "Ya existe una entrega en $Salida" }
    $Mapas = '/Engine/Maps/Entry'
    if (-not $OmitirEditor) {
        $Mapas += '+/Game/Mapas/L_Referencia+/Game/Mapas/L_PasoLab+/Game/Mapas/L_Subida+/Game/Mapas/L_Recursos+/Game/Mapas/L_Vacio'
    }
    & $UAT BuildCookRun "-project=$Proyecto" -noP4 -platform=Win64 -clientconfig=Development -build -cook "-map=$Mapas" -stage -pak -archive "-archivedirectory=$Salida" -utf8output
    if ($LASTEXITCODE -ne 0) { throw 'Fallo BuildCookRun' }
    if (-not (Test-Path -LiteralPath $Salida -PathType Container)) { throw "BuildCookRun no genero $Salida" }
    $Archivos = @(Get-ChildItem -LiteralPath $Salida -Recurse -File | Where-Object { $_.Length -gt 0 })
    $Cliente = $Archivos | Where-Object { $_.Name -eq 'Sepulveda.exe' } |
        Sort-Object { $_.FullName.Length } | Select-Object -First 1
    if ($null -eq $Cliente) { throw "Falta Sepulveda.exe en $Salida" }
    $Contenedores = @($Archivos | Where-Object { $_.Extension -in @('.pak','.utoc') })
    if ($Contenedores.Count -eq 0) { throw "Sin paquetes .pak ni .utoc en $Salida" }
    if (($Contenedores.Extension -contains '.utoc') -and ($Archivos.Extension -notcontains '.ucas')) {
        throw "Hay un indice .utoc sin archivos de datos .ucas en $Salida"
    }
    Write-Output "Cliente para Windows en $($Cliente.FullName)"
}
