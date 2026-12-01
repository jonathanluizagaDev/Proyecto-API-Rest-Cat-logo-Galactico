# Compatible con Windows PowerShell 5.1 y PowerShell 7.
$ErrorActionPreference = 'Stop'
$ec4Root = Split-Path -Parent $PSScriptRoot
$ec4EnvPath = Join-Path $ec4Root '.env'
if (Test-Path -LiteralPath $ec4EnvPath) {
    Write-Host 'Ya existe .env. Se conserva sin cambios. No regeneres claves de una base existente.'
    return
}
function New-Ec4Bytes([int]$Count) {
    $bytes = New-Object byte[] $Count
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    return ,$bytes
}
function New-Ec4Hex([int]$Count) {
    return ([BitConverter]::ToString((New-Ec4Bytes $Count))).Replace('-', '').ToLowerInvariant()
}
$lines = @(
    "MYSQL_ROOT_PASSWORD=$(New-Ec4Hex 24)"
    "MYSQL_PASSWORD=$(New-Ec4Hex 24)"
    "JWT_CLAVE=$(New-Ec4Hex 48)"
    "CIFRADO_CLAVE=$([Convert]::ToBase64String((New-Ec4Bytes 32)))"
    'ADMIN_CORREO=admin@ec4.local'
    "ADMIN_PASSWORD=$(New-Ec4Hex 24)"
    'CORS_ORIGEN=http://localhost:5173'
)
# Creación exclusiva: nunca trunca un archivo preexistente. UTF-8 sin BOM.
$stream = [System.IO.File]::Open($ec4EnvPath, [System.IO.FileMode]::CreateNew)
try {
    $bytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes(($lines -join "`n") + "`n")
    $stream.Write($bytes, 0, $bytes.Length)
} finally { $stream.Dispose() }
Write-Host '.env creado con claves aleatorias. Administrador: admin@ec4.local.'
Write-Host 'Consulta ADMIN_PASSWORD en .env desde tu editor; no compartas este archivo.'
