<#
.SYNOPSIS
    Sobe o projeto pelo Docker (caminho oficial) com um comando e valida que está funcionando.

.DESCRIPTION
    Resolve sozinho os dois problemas que mais travam o "docker compose up --build" no Windows:
      1. Docker Desktop fechado ("failed to connect to the docker API ... dockerDesktopLinuxEngine"):
         o script abre o Docker Desktop e espera o motor ligar.
      2. Ollama do Windows usando a porta 11434: o script remapeia a porta do Ollama do compose
         para 11435 (variável OLLAMA_PORT) só para esta execução.

    Depois sobe os serviços e valida de ponta a ponta:
      - a API responde em /health com os índices carregados;
      - uma pergunta coberta pela documentação é respondida com citação;
      - uma pergunta fora dela é recusada;
      - a interface responde.

    Nunca usa "down -v": os modelos baixados (~2,3 GB) ficam guardados entre as execuções.
    Na primeira vez, baixa imagens e modelos (5 a 15 minutos; as próximas levam cerca de 20 s).

.PARAMETER Parar
    Para os serviços (docker compose down, sem -v). O Docker Desktop continua aberto.

.PARAMETER ComPrint
    Baixa também o modelo de visão (qwen2.5vl:3b, ~3,2 GB), para perguntas com print.

.PARAMETER SemNavegador
    Não abre a interface no navegador no final.

.PARAMETER EsperaMinutos
    Tempo máximo de espera pela API na primeira subida. Padrão: 30.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\docker_up.ps1

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\docker_up.ps1 -Parar
#>
[CmdletBinding()]
param(
    [switch]$Parar,
    [switch]$ComPrint,
    [switch]$SemNavegador,
    [int]$EsperaMinutos = 30
)

$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $Root
[Console]::OutputEncoding = [Text.Encoding]::UTF8

function Write-Step([string]$Message) { Write-Host "==> $Message" -ForegroundColor Cyan }
function Stop-WithError([string]$Message) { Write-Host "ERRO: $Message" -ForegroundColor Red; exit 1 }

function Test-DockerEngine {
    docker info 2>$null | Out-Null
    return ($LASTEXITCODE -eq 0)
}

function Get-PortOwner([int]$Port) {
    $conn = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $conn) { return $null }
    $proc = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
    if ($proc) { return $proc.ProcessName }
    return "desconhecido"
}

# --- 1. Docker instalado e motor ligado --------------------------------------------------
function Find-DockerBin {
    foreach ($dir in @(
            (Join-Path $env:ProgramFiles "Docker\Docker\resources\bin"),
            (Join-Path $env:LOCALAPPDATA "Programs\DockerDesktop\resources\bin"))) {
        if (Test-Path (Join-Path $dir "docker.exe")) { return $dir }
    }
    return $null
}

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    # Recém-instalado, o docker só entra no PATH de janelas novas: procura nos lugares padrão
    $bin = Find-DockerBin
    if ($bin) { $env:Path = "$env:Path;$bin" }
}
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host ""
    Write-Host "O Docker Desktop não está instalado neste computador." -ForegroundColor Yellow
    Write-Host "  [1] Instalar o Docker Desktop agora, pelo winget (gratuito, ~2 GB; depois é preciso reiniciar o Windows)"
    Write-Host "  [2] Rodar sem Docker, pelo caminho Windows (instala o Python e o Ollama, se faltarem)"
    Write-Host "  [3] Sair"
    $choice = Read-Host "Escolha 1, 2 ou 3 [1]"
    if ([string]::IsNullOrWhiteSpace($choice)) { $choice = "1" }
    switch ($choice.Trim()) {
        "1" {
            if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
                Stop-WithError "O winget não está disponível. Baixe o Docker Desktop em https://www.docker.com/products/docker-desktop/ , instale, reinicie o Windows e rode este script de novo."
            }
            Write-Step "Instalando o Docker Desktop pelo winget (instalador oficial da Docker; pode pedir permissão de administrador)"
            winget install -e --id Docker.DockerDesktop --accept-source-agreements --accept-package-agreements
            if ($LASTEXITCODE -ne 0) {
                Stop-WithError "A instalação não terminou. Instale à mão em https://www.docker.com/products/docker-desktop/ e rode este script de novo."
            }
            Write-Host ""
            Write-Step "Docker Desktop instalado. Faltam 3 passos: 1) reiniciar o Windows, 2) abrir o Docker Desktop e aceitar os termos, 3) rodar .\iniciar.cmd de novo."
            exit 0
        }
        "2" {
            Write-Step "Seguindo pelo caminho Windows, sem Docker (scripts\instalar.ps1)"
            & (Join-Path $PSScriptRoot "instalar.ps1") -Iniciar
            exit $LASTEXITCODE
        }
        default {
            Write-Host "Saindo. Quando o Docker estiver instalado, rode .\iniciar.cmd de novo."
            exit 1
        }
    }
}

if (-not (Test-DockerEngine)) {
    $desktop = @(
        (Join-Path $env:ProgramFiles "Docker\Docker\Docker Desktop.exe"),
        (Join-Path $env:LOCALAPPDATA "Programs\DockerDesktop\Docker Desktop.exe")
    ) | Where-Object { Test-Path $_ } | Select-Object -First 1
    if (-not $desktop) {
        Stop-WithError "O motor do Docker está parado e não achei o Docker Desktop para abri-lo. Abra-o pelo menu Iniciar e rode este script de novo."
    }
    Write-Step "O motor do Docker está parado (erro 'failed to connect to the docker API'). Abrindo o Docker Desktop..."
    Start-Process -FilePath $desktop
    Write-Host "  Aguardando o motor ligar (até 4 minutos; na primeira vez o Docker Desktop pode pedir para aceitar os termos)..." -ForegroundColor DarkGray
    $started = Get-Date
    $deadline = $started.AddMinutes(4)
    $lastNote = 0
    while (-not (Test-DockerEngine) -and (Get-Date) -lt $deadline) {
        Start-Sleep -Seconds 3
        $elapsed = [int]((Get-Date) - $started).TotalSeconds
        if ($elapsed -ge $lastNote + 15) {
            $lastNote = $elapsed
            Write-Host "  ... Docker iniciando ($elapsed s). Não feche esta janela: o script continua sozinho quando ele ligar." -ForegroundColor DarkGray
        }
    }
    if (-not (Test-DockerEngine)) {
        Stop-WithError "O Docker Desktop não ficou pronto em 4 minutos. Olhe a janela dele: pode estar pedindo para aceitar os termos, ou avisando que falta o WSL 2 (rode 'wsl --update') ou que a virtualização está desligada na BIOS. Quando aparecer 'Engine running', rode este script de novo."
    }
}
Write-Step "Docker pronto: motor $((docker info --format '{{.ServerVersion}}' 2>$null))"

# --- Parar ----------------------------------------------------------------------------------
if ($Parar) {
    Write-Step "Parando os serviços (docker compose down, sem apagar os modelos)"
    docker compose down
    exit $LASTEXITCODE
}

# --- 2. Verificação do ambiente -------------------------------------------------------------
Write-Step "Verificando o ambiente"
Write-Host "  [OK] Docker e motor funcionando" -ForegroundColor Green

$running = @(docker compose ps -q 2>$null | Where-Object { $_ })
if ($running.Count -gt 0) {
    Write-Host "  [OK] os serviços já estão de pé ($($running.Count) containers); só vou conferir" -ForegroundColor Green
} else {
    foreach ($port in 8000, 8501, 6333) {
        $owner = Get-PortOwner $port
        if ($owner) {
            Stop-WithError "A porta $port já está em uso por '$owner'. Se for o caminho Windows (run_local.ps1), pare a interface com Ctrl+C e feche a janela 'RAG API'; os dois caminhos usam as mesmas portas."
        }
    }
    Write-Host "  [OK] portas 8000, 8501 e 6333 livres" -ForegroundColor Green
}

if (-not $env:OLLAMA_PORT) {
    $owner = Get-PortOwner 11434
    if ($owner -and $owner -notmatch "docker|wsl|vpnkit") {
        $env:OLLAMA_PORT = "11435"
        Write-Host "  [AVISO] o Ollama do Windows ('$owner') usa a porta 11434: o Ollama do Docker vai usar a 11435 (já resolvido)" -ForegroundColor Yellow
    } else {
        Write-Host "  [OK] porta 11434 livre para o Ollama do Docker" -ForegroundColor Green
    }
}

$ramGb = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 1)
$freeGb = [math]::Round((Get-PSDrive -Name $Root.Substring(0, 1)).Free / 1GB, 1)
if ($ramGb -ge 8 -and $freeGb -ge 10) {
    Write-Host "  [OK] memória $ramGb GB e disco livre $freeGb GB" -ForegroundColor Green
} else {
    Write-Host "  [AVISO] memória $ramGb GB (mínimo 8) e disco livre $freeGb GB (mínimo 10): pode ficar lento ou faltar espaço" -ForegroundColor Yellow
}

$cached = @(docker volume ls -q --filter "name=rag-docs_ollama_data" 2>$null | Where-Object { $_ })
if ($cached.Count -gt 0) {
    Write-Host "  [OK] modelos de IA já baixados: a subida deve levar cerca de 20 segundos" -ForegroundColor Green
} else {
    Write-Host "  [AVISO] primeira vez neste computador: vai baixar ~2,3 GB de modelos e levar de 5 a 15 minutos" -ForegroundColor Yellow
}
if ($ComPrint) { $env:PULL_VISION_MODEL = "true"; Write-Host "  [AVISO] modelo de visão incluído (+3,2 GB na primeira vez)" -ForegroundColor Yellow }

# --- 3. Subir ---------------------------------------------------------------------------------
Write-Step "Subindo os serviços (docker compose up --build -d). Na primeira vez baixa imagens e modelos: 5 a 15 minutos."
$t0 = Get-Date
docker compose up --build -d
if ($LASTEXITCODE -ne 0) {
    Write-Host "Veja o que falhou: docker compose ps -a   e   docker compose logs --tail 50 <serviço>" -ForegroundColor Yellow
    Stop-WithError "O docker compose up falhou."
}

# --- 4. Esperar a API -------------------------------------------------------------------------
Write-Step "Esperando a API ficar pronta (até $EsperaMinutos minutos)"
$health = $null
$lastNote = 0
$deadline = (Get-Date).AddMinutes($EsperaMinutos)
while (-not $health -and (Get-Date) -lt $deadline) {
    try {
        $h = Invoke-RestMethod "http://localhost:8000/health" -TimeoutSec 5
        if ($h.status -eq "ok") { $health = $h }
    } catch { $health = $null }
    if (-not $health) {
        Start-Sleep -Seconds 5
        $elapsed = [int]((Get-Date) - $t0).TotalSeconds
        if ($elapsed -ge $lastNote + 30) {
            $lastNote = $elapsed
            Write-Host "  ... ainda preparando ($elapsed s). Na primeira vez baixa e indexa os modelos; é normal demorar." -ForegroundColor DarkGray
        }
    }
}
if (-not $health) {
    Write-Host "Veja o que está acontecendo: docker compose ps -a   e   docker compose logs --tail 50 api ingest ollama-pull" -ForegroundColor Yellow
    Stop-WithError "A API não ficou pronta em $EsperaMinutos minutos."
}
$minutes = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
$collections = ($health.collections.PSObject.Properties | ForEach-Object { "$($_.Name)=$($_.Value)" }) -join ", "
Write-Step "API pronta em $minutes min: llm_mode=$($health.llm_mode), qdrant_mode=$($health.qdrant_mode), chunks: $collections"

# --- 5. Validar de ponta a ponta -------------------------------------------------------------
Write-Step "Validação: uma pergunta coberta pela documentação e uma fora dela (pode levar 1 minuto)"
$checks = @(
    [pscustomobject]@{ Question = "Como compartilho fixtures entre vários arquivos de teste?"; Refuse = $false },
    [pscustomobject]@{ Question = "O que é HTML?"; Refuse = $true }
)
$failed = 0
foreach ($check in $checks) {
    $body = [Text.Encoding]::UTF8.GetBytes((@{ question = $check.Question } | ConvertTo-Json))
    try {
        $r = Invoke-RestMethod "http://localhost:8000/ask" -Method Post -ContentType "application/json; charset=utf-8" -Body $body -TimeoutSec 300
    } catch {
        $failed++
        Write-Host "  [FALHA] '$($check.Question)': $($_.Exception.Message)" -ForegroundColor Red
        continue
    }
    $sources = ($r.citations | ForEach-Object { $_.source } | Select-Object -Unique) -join ", "
    if ($check.Refuse -and $r.refused) {
        Write-Host "  [OK] '$($check.Question)': recusou, como esperado ($($r.refusal_reason))" -ForegroundColor Green
    } elseif (-not $check.Refuse -and -not $r.refused -and $sources) {
        Write-Host "  [OK] '$($check.Question)': respondeu citando $sources ($([math]::Round($r.latency_ms / 1000, 1)) s)" -ForegroundColor Green
    } else {
        $failed++
        $expected = if ($check.Refuse) { "recusar" } else { "responder com citação" }
        Write-Host "  [FALHA] '$($check.Question)': deveria $expected (refused=$($r.refused), motivo=$($r.refusal_reason))" -ForegroundColor Red
    }
}
try {
    $ui = Invoke-WebRequest "http://localhost:8501/_stcore/health" -UseBasicParsing -TimeoutSec 10
    if ($ui.Content.Trim() -eq "ok") { Write-Host "  [OK] interface respondendo em http://localhost:8501" -ForegroundColor Green }
    else { $failed++; Write-Host "  [FALHA] a interface respondeu '$($ui.Content.Trim())'" -ForegroundColor Red }
} catch {
    $failed++
    Write-Host "  [FALHA] a interface não respondeu em http://localhost:8501: $($_.Exception.Message)" -ForegroundColor Red
}

if ($failed -gt 0) {
    Write-Host "Veja: docker compose logs --tail 50 api frontend" -ForegroundColor Yellow
    Stop-WithError "$failed verificação(ões) falharam."
}

Write-Host ""
Write-Step "Tudo funcionando pelo Docker."
Write-Host "  Interface: http://localhost:8501"
Write-Host "  API:       http://localhost:8000/docs"
Write-Host "  Para parar: powershell -ExecutionPolicy Bypass -File scripts\docker_up.ps1 -Parar   (nunca use 'down -v': apagaria os modelos)"
if (-not $SemNavegador) { Start-Process "http://localhost:8501" }
