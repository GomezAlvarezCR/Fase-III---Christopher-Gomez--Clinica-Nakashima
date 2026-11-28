
# Reconciliacion GitOps - Clinica Nakashima
$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..")

function Verificar-Comando {
    if ($LASTEXITCODE -ne 0) {
        throw "Error ejecutando comando externo"
    }
}

# Verificar que Docker este disponible
docker info --format '{{.ServerVersion}}'
Verificar-Comando

# Evitar desplegar cambios locales no aprobados
$cambios = git status --porcelain
Verificar-Comando

if ($cambios) {
    throw "Existen cambios locales sin registrar"
}

# Recuperar el estado deseado desde GitHub
git fetch origin main
Verificar-Comando

git switch main
Verificar-Comando

git merge --ff-only origin/main
Verificar-Comando

$deseado = (git rev-parse origin/main).Trim()
$local = (git rev-parse HEAD).Trim()

if ($local -ne $deseado) {
    throw "La rama local no coincide con GitHub"
}

$env:GIT_COMMIT = $deseado

# Identificar el contenedor actual
$actual = ""
$estado = "ausente"

$contenedor = docker ps -aq --filter "name=^/nakashima-ia-fase3$"
Verificar-Comando

if ($contenedor) {
    $inspeccion = docker inspect nakashima-ia-fase3 | ConvertFrom-Json
    Verificar-Comando

    $actual = $inspeccion[0].Config.Labels.git_commit
    Verificar-Comando

    if (-not $inspeccion[0].State.Running) {
        $estado = "detenido"
    } else {
        $estado = $inspeccion[0].State.Health.Status
}
}

Write-Host "Commit deseado: $deseado"
Write-Host "Commit desplegado: $actual"
Write-Host "Estado actual: $estado"

$accion = "sin_cambios"

# Corregir diferencias en version o disponibilidad
if ($actual -ne $deseado -or $estado -ne "healthy") {

    Write-Host "Reconciliando despliegue..."

    docker compose up -d --build --force-recreate --wait
    Verificar-Comando

    $accion = "reconciliado"

} else {

    Write-Host "El despliegue coincide con Git."

}

# Validar disponibilidad y modelo
$health = Invoke-RestMethod `
    http://127.0.0.1:8000/health

if ($health.estado -ne "ok" -or
    $health.modelo_cargado -ne $true -or
    $health.version_modelo -ne "1.0.0") {

    throw "El despliegue no supero la validacion"

}

$inspeccionFinal = docker inspect nakashima-ia-fase3 | ConvertFrom-Json
Verificar-Comando

$final = $inspeccionFinal[0].Config.Labels.git_commit
Verificar-Comando

if ($final -ne $deseado) {
    throw "El commit desplegado no coincide con Git"
}

# Registrar evidencia de reconciliacion
New-Item -ItemType Directory `
    -Force -Path evidencias | Out-Null

$registro = [ordered]@{
    fecha_utc = [DateTime]::UtcNow.ToString("o")
    commit_deseado = $deseado
    commit_anterior = $actual
    commit_desplegado = $final
    estado_anterior = $estado
    accion = $accion
    version_modelo = $health.version_modelo
    resultado = "APROBADO"
}

$json = $registro | ConvertTo-Json -Compress

Add-Content `
    -Path evidencias\gitops_auditoria.jsonl `
    -Value $json `
    -Encoding utf8

$registro | ConvertTo-Json

Write-Host "Reconciliacion completada." `
    -ForegroundColor Green
