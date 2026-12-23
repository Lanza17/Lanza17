<#
.SYNOPSIS
  Vuelve el sitio a una version anterior sin borrar historia.
.DESCRIPTION
  Copia los archivos de una etiqueta (por ejemplo v1.0.0) y los guarda como un commit nuevo.
  Antes deja una etiqueta de respaldo en el punto actual. No toca nada fuera de este repositorio.
  Funciona en Windows PowerShell 5.1 (powershell.exe) y en PowerShell 7 (pwsh).
.PARAMETER Version
  Etiqueta a la que se vuelve. Si falta, usa la anterior a la ultima.
.PARAMETER Publicar
  Tambien sube el commit a GitHub. Sin esto, todo queda en tu PC.
.EXAMPLE
  .\Volver.ps1 -WhatIf
  Muestra que haria, sin cambiar nada.
.EXAMPLE
  .\Volver.ps1 -Version v1.0.0 -Publicar
#>
[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'High')]
param(
    [ValidatePattern('^v\d+\.\d+\.\d+$')]
    [string]$Version,
    [switch]$Publicar
)

$ErrorActionPreference = 'Stop'

function Invoke-Git {
    $salida = & git -C $PSScriptRoot @args
    if ($LASTEXITCODE -ne 0) { throw "Fallo: git $($args -join ' ')" }
    $salida
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'No encontre git.' }
if (Invoke-Git status --porcelain) { throw 'Hay cambios sin guardar. Hace un commit o descartalos antes de volver.' }

$etiquetas = @(Invoke-Git tag '--sort=-v:refname' | Where-Object { $_ -match '^v\d+\.\d+\.\d+$' })
if (-not $Version) {
    if ($etiquetas.Count -lt 2) { throw 'Todavia no hay una version anterior a la que volver.' }
    $Version = $etiquetas[1]
}
if ($etiquetas -notcontains $Version) { throw "No existe la etiqueta $Version. Hay: $($etiquetas -join ', ')" }

$cambios = @(Invoke-Git diff --relative --name-status HEAD $Version '--' '.')
if ($cambios.Count -eq 0) { Write-Output "El sitio ya es igual a $Version."; return }
Write-Output "Archivos que cambian al volver a ${Version}:"
$cambios | ForEach-Object { Write-Output "  $_" }

if ($PSCmdlet.ShouldProcess($PSScriptRoot, "Volver a $Version")) {
    $respaldo = 'respaldo/' + (Get-Date -Format 'yyyyMMdd-HHmmss')
    Invoke-Git tag $respaldo
    Invoke-Git restore "--source=$Version" --staged --worktree '--' '.'
    Invoke-Git commit --quiet -m "Volver a $Version"
    Write-Output "Listo. El punto anterior quedo en la etiqueta $respaldo."
    if ($Publicar) {
        Invoke-Git push
        # subtree solo funciona desde la raiz del repositorio.
        Invoke-Git -C (Invoke-Git rev-parse --show-toplevel) subtree push --prefix sitio/docs origin gh-pages
    }
    else { Write-Output 'Para publicarlo, usa los comandos del README.' }
}
