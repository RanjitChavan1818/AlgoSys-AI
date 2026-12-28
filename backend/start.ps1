$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    node "$PSScriptRoot\django-client.cjs"
} finally {
    Pop-Location
}
