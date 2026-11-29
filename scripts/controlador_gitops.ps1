
# Controlador periodico GitOps - Fase III

param(
    [int]$Intervalo = 30,
    [int]$Ciclos = 3
)

$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..")

New-Item -ItemType Directory `
    -Force -Path evidencias | Out-Null

for ($i = 1; $i -le $Ciclos; $i++) {

    Write-Host "`n===== CICLO $i DE $Ciclos =====" `
        -ForegroundColor Cyan

    $inicio = Get-Date

    powershell.exe -NoProfile `
        -ExecutionPolicy Bypass `
        -File .\scripts\reconciliar_gitops.ps1

    $codigo = $LASTEXITCODE

    $registro = [ordered]@{
        fecha_utc = [DateTime]::UtcNow.ToString("o")
        ciclo = $i
        intervalo_segundos = $Intervalo
        duracion_segundos = [Math]::Round(
            ((Get-Date) - $inicio).TotalSeconds, 3
        )
        codigo_salida = $codigo
        resultado = if ($codigo -eq 0) {
            "APROBADO"
        } else {
            "ERROR"
        }
    }

    $registro | ConvertTo-Json -Compress |
        Add-Content `
        -Path evidencias\controlador_gitops.jsonl `
        -Encoding utf8

    if ($codigo -ne 0) {
        Write-Warning "Reconciliacion no completada."
    }

    if ($i -lt $Ciclos) {

        Write-Host "Proxima revision en $Intervalo segundos"

        Start-Sleep -Seconds $Intervalo
    }
}

Write-Host "`nCiclos de reconciliacion completados." `
    -ForegroundColor Green
