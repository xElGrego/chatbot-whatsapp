# Levanta PostgreSQL + Redis y verifica que estén listos.
# Uso: .\scripts\start_db.ps1

Write-Host "Levantando contenedores..." -ForegroundColor Cyan
docker compose up -d db redis

Write-Host "Esperando que PostgreSQL esté listo..." -ForegroundColor Yellow
$maxRetries = 20
$retries = 0
do {
    Start-Sleep -Seconds 2
    $ready = docker compose exec db pg_isready -U chatbot -d chatbot_whatsapp 2>&1
    $retries++
} while ($ready -notmatch "accepting connections" -and $retries -lt $maxRetries)

if ($retries -ge $maxRetries) {
    Write-Host "PostgreSQL no respondio a tiempo." -ForegroundColor Red
    exit 1
}

Write-Host "PostgreSQL listo." -ForegroundColor Green
Write-Host ""
Write-Host "Conexion:" -ForegroundColor Cyan
Write-Host "  Host:     localhost:5432"
Write-Host "  DB:       chatbot_whatsapp"
Write-Host "  Usuario:  chatbot"
Write-Host "  Password: chatbot123"
Write-Host ""
Write-Host "String de conexion:" -ForegroundColor Cyan
Write-Host "  postgresql+asyncpg://chatbot:chatbot123@localhost:5432/chatbot_whatsapp"
