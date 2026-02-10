# Script de Inicializacao da Aplicacao - Alplastic
# Este script automatiza a ativacao do ambiente virtual e execucao do Streamlit no Windows.

$ErrorActionPreference = "Stop"

# Garante que o script rode no diretorio onde ele esta localizado
Set-Location $PSScriptRoot

Write-Host "------------------------------------------" -ForegroundColor Cyan
Write-Host "   Iniciando Ambiente Alplastic     " -ForegroundColor Cyan
Write-Host "------------------------------------------" -ForegroundColor Cyan

# 1. Verifica se o Python esta instalado
try {
    python --version | Out-Null
}
catch {
    Write-Error "Python nao encontrado! Instale o Python para continuar."
    exit
}

# 2. Gerencia o Ambiente Virtual (.venv)
if (Test-Path ".venv") {
    Write-Host "==> [.venv] detectado com sucesso." -ForegroundColor Green
}
else {
    Write-Host "==> [.venv] nao encontrado. Criando ambiente virtual..." -ForegroundColor Yellow
    python -m venv .venv
    Write-Host "==> Ambiente virtual criado com sucesso." -ForegroundColor Green
}

# 3. Define caminhos do Ambiente Virtual
$pythonExe = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$streamlitExe = Join-Path $PSScriptRoot ".venv\Scripts\streamlit.exe"

if (!(Test-Path $pythonExe)) {
    Write-Error "ERRO: Executavel do Python nao encontrado em $pythonExe"
    exit
}

# 4. Verifica e instala dependencias (Otimizado)
if (Test-Path "requirements.txt") {
    $reqHash = Get-FileHash "requirements.txt" | Select-Object -ExpandProperty Hash
    $lastInstallFile = ".venv\.last_install"
    $needsInstall = $true

    if (Test-Path $lastInstallFile) {
        $lastHash = Get-Content $lastInstallFile
        if ($lastHash -eq $reqHash) {
            $needsInstall = $false
        }
    }

    if ($needsInstall) {
        Write-Host "==> Atualizando dependencias no .venv (isso pode levar alguns minutos)..." -ForegroundColor Blue
        & $pythonExe -m pip install -r requirements.txt --disable-pip-version-check
        if ($LASTEXITCODE -eq 0) {
            $reqHash | Out-File -FilePath $lastInstallFile -Encoding ascii
            Write-Host "==> Dependencias atualizadas com sucesso." -ForegroundColor Green
        }
        else {
            Write-Host "==> [ERRO] Falha ao instalar dependencias." -ForegroundColor Red
            exit
        }
    }
    else {
        Write-Host "==> Dependencias ja estao atualizadas no .venv." -ForegroundColor Green
    }
}
else {
    Write-Host "==> [AVISO] requirements.txt nao encontrado." -ForegroundColor Red
}

# 5. Inicializa a Aplicacao
Write-Host ""
Write-Host "------------------------------------------" -ForegroundColor Magenta
Write-Host "   Subindo Servidor Streamlit...          " -ForegroundColor Magenta
Write-Host "------------------------------------------" -ForegroundColor Magenta
Write-Host ""

# Forçamos o uso do executável do venv
streamlit run app.py --server.address localhost --server.port 8507 
