<#
.SYNOPSIS
    RadiNet (SE363.R11 - Nhom 9) - Trinh khoi chay nhanh cac che do Demo & Kiem thu
.EXAMPLE
    .\run_demo.ps1                # Mo menu tuong tac chon so 1..9
    .\run_demo.ps1 live-ai        # Chay Live (5 nguon mien phi) + AI 4/4 mo hinh
    .\run_demo.ps1 sim-ai         # Chay Simulation (3.818 mau can bang) + AI 4/4 mo hinh
    .\run_demo.ps1 live-full      # Chay Live + AI + Apify (full 100%)
    .\run_demo.ps1 status         # Kiem tra nhanh Docker, AI :8001, Dashboard :8050
#>
param(
    [string]$Mode = ""
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonExe = Join-Path $RootDir ".venv\Scripts\python.exe"
$RunnerPy = Join-Path $RootDir "bigdata\run_streaming_pipeline.py"
$ComposeFile = Join-Path $RootDir "bigdata\docker-compose.yml"

if (-not (Test-Path $PythonExe)) {
    Write-Host "[LOI] Khong tim thay Python venv tai: $PythonExe" -ForegroundColor Red
    exit 1
}

function Invoke-Pipeline {
    param([string[]]$ArgsList, [string]$Label)
    Write-Host ""
    Write-Host "======================================================================" -ForegroundColor Cyan
    Write-Host "  DANG KHOI CHAY: $Label" -ForegroundColor Green
    Write-Host "  Dashboard : http://localhost:8050" -ForegroundColor Yellow
    Write-Host "  AI Health : http://localhost:8001/health" -ForegroundColor Yellow
    Write-Host "  Kafka UI  : http://localhost:8080" -ForegroundColor Yellow
    Write-Host "  (Nhan Ctrl + C trong cua so nay de dung sach toan bo he thong)" -ForegroundColor DarkGray
    Write-Host "======================================================================" -ForegroundColor Cyan
    Write-Host ""
    Set-Location $RootDir
    & $PythonExe $RunnerPy @ArgsList
}

function Show-HealthStatus {
    Write-Host ""
    Write-Host "=== KIEM TRA NHANH SUC KHOE HE THONG RADINET ===" -ForegroundColor Cyan
    Write-Host "[1] Docker Containers:" -ForegroundColor Yellow
    $oldPref = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    $dockerOut = docker ps --filter "name=se363-" --format "table {{.Names}}`t{{.Status}}`t{{.Ports}}" 2>&1
    $dockerCode = $LASTEXITCODE
    $ErrorActionPreference = $oldPref
    if ($dockerCode -ne 0) {
        Write-Host "    DOCKER DESKTOP CHUA MO! Hay mo Docker Desktop truoc khi chay demo." -ForegroundColor Red
    } else {
        $dockerOut | ForEach-Object { Write-Host "    $_" }
    }

    Write-Host "`n[2] AI Microservice (http://localhost:8001/health):" -ForegroundColor Yellow
    try {
        $ai = Invoke-RestMethod -Uri "http://localhost:8001/health" -TimeoutSec 3
        Write-Host ("    ONLINE | status=" + $ai.status + " | models=" + ($ai.models | ConvertTo-Json -Compress)) -ForegroundColor Green
    } catch {
        Write-Host "    OFFLINE (chua bat hoac dang khoi dong ~5 giay)" -ForegroundColor DarkYellow
    }

    Write-Host "`n[3] Dashboard Server (http://localhost:8050/api/metrics/system-health):" -ForegroundColor Yellow
    try {
        $dash = Invoke-RestMethod -Uri "http://localhost:8050/api/metrics/system-health" -TimeoutSec 3
        Write-Host ("    ONLINE | mode=" + $dash.mode + " | redis=" + $dash.redis_status) -ForegroundColor Green
    } catch {
        Write-Host "    OFFLINE" -ForegroundColor DarkYellow
    }
    Write-Host ""
}

function Toggle-RedisFailover {
    $redisUp = docker ps --filter "name=se363-redis-serving" --format "{{.Names}}"
    if ($redisUp -match "se363-redis-serving") {
        Write-Host "[DEMO FAILOVER] Dang TAT Redis (se363-redis-serving)..." -ForegroundColor Yellow
        docker stop se363-redis-serving
        Write-Host "[OK] Redis da TAT -> Mo http://localhost:8050 de xem Dashboard van song nho Local JSON Failover!" -ForegroundColor Green
    } else {
        Write-Host "[DEMO FAILOVER] Dang BAT LAI Redis (se363-redis-serving)..." -ForegroundColor Yellow
        docker start se363-redis-serving
        Write-Host "[OK] Redis da BAT LAI -> He thong tu dong phuc hoi ket noi Redis!" -ForegroundColor Green
    }
}

function Restart-DockerStack {
    Write-Host "[DOCKER] Khoi dong / khoi dong lai Kafka KRaft + Kafka UI + Redis..." -ForegroundColor Cyan
    docker compose -f $ComposeFile down
    docker compose -f $ComposeFile up -d
    docker ps --filter "name=se363-" --format "table {{.Names}}`t{{.Status}}`t{{.Ports}}"
}

function Run-Tests {
    Set-Location $RootDir
    Write-Host "[TEST 1/2] Chay Unit Tests he thong..." -ForegroundColor Cyan
    & $PythonExe -m unittest discover -s tests -p "test_*.py"
    Write-Host "`n[TEST 2/2] Chay Danh gia Dinh vi OSM ngoai tuyen (16/16)..." -ForegroundColor Cyan
    & $PythonExe -m scripts.evaluate_geolocation data/processed/geolocation_review_sample.jsonl --index data/osm_named_roads.sqlite3 --baseline-results data/processed/geolocation_review_results.json
}

function Dispatch-Choice {
    param([string]$Choice)
    switch ($Choice.ToLower()) {
        "1"         { Invoke-Pipeline @("--mode", "live", "--enable-ai") "LIVE MODE (5 nguon mien phi) + AI 4/4 MO HINH THAT" }
        "live-ai"   { Invoke-Pipeline @("--mode", "live", "--enable-ai") "LIVE MODE (5 nguon mien phi) + AI 4/4 MO HINH THAT" }

        "2"         { Invoke-Pipeline @("--mode", "simulation", "--enable-ai") "SIMULATION MODE (3.818 mau can bang) + AI 4/4 MO HINH THAT" }
        "sim-ai"    { Invoke-Pipeline @("--mode", "simulation", "--enable-ai") "SIMULATION MODE (3.818 mau can bang) + AI 4/4 MO HINH THAT" }

        "3"         { Invoke-Pipeline @("--mode", "live", "--enable-ai", "--enable-apify") "LIVE FULL 100% (Free + Apify MXH + AI 4/4 MO HINH THAT)" }
        "live-full" { Invoke-Pipeline @("--mode", "live", "--enable-ai", "--enable-apify") "LIVE FULL 100% (Free + Apify MXH + AI 4/4 MO HINH THAT)" }

        "4"         { Invoke-Pipeline @("--mode", "live") "LIVE MODE (Khong AI - Nhanh/Nhe)" }
        "live"      { Invoke-Pipeline @("--mode", "live") "LIVE MODE (Khong AI - Nhanh/Nhe)" }

        "5"         { Invoke-Pipeline @("--mode", "simulation") "SIMULATION MODE (Khong AI - Nhanh/Nhe)" }
        "sim"       { Invoke-Pipeline @("--mode", "simulation") "SIMULATION MODE (Khong AI - Nhanh/Nhe)" }

        "6"         { Restart-DockerStack }
        "docker"    { Restart-DockerStack }

        "7"         { Toggle-RedisFailover }
        "failover"  { Toggle-RedisFailover }

        "8"         { Show-HealthStatus }
        "status"    { Show-HealthStatus }

        "9"         { Run-Tests }
        "test"      { Run-Tests }

        "0"         { return }
        default     { Write-Host "Lua chon khong hop le: $Choice" -ForegroundColor Red }
    }
}

if ($Mode -ne "") {
    Dispatch-Choice $Mode
    exit $LASTEXITCODE
}

Clear-Host
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "   RADINET (SE363.R11 - NHOM 9) - MENU KHOI CHAY DEMO BAO CAO" -ForegroundColor White
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "  [1] LIVE + AI (Khuyen dung)     : 5 nguon mien phi + AI 4/4 mo hinh" -ForegroundColor Green
Write-Host "  [2] SIMULATION + AI (Khuyen dung): 3.818 tin can bang + PhoBERT that" -ForegroundColor Green
Write-Host "  [3] LIVE + AI + APIFY (Full)    : Cao sau TikTok/FB + AI 4/4 mo hinh" -ForegroundColor Yellow
Write-Host "  --------------------------------------------------------------------" -ForegroundColor DarkGray
Write-Host "  [4] LIVE (Khong AI - Nhe)       : Chi chay Pipeline + Dashboard"
Write-Host "  [5] SIMULATION (Khong AI - Nhe) : Chi chay Replay + Dashboard"
Write-Host "  --------------------------------------------------------------------" -ForegroundColor DarkGray
Write-Host "  [6] Khoi dong / Reset Docker    : Kafka KRaft + Kafka UI + Redis"
Write-Host "  [7] Demo Redis Failover         : Tat / Bat lai Redis kiem chung du phong"
Write-Host "  [8] Kiem tra suc khoe he thong  : Docker + AI :8001 + Dashboard :8050"
Write-Host "  [9] Chay bo kiem thu tu dong    : Unit Tests + OSM Benchmark (16/16)"
Write-Host "  [0] Thoat"
Write-Host "======================================================================" -ForegroundColor Cyan

$pick = Read-Host "Chon so (1-9)"
Dispatch-Choice $pick
