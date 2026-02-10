@echo off
:: Navega para o diretório da aplicação
cd /d "c:\Users\walte\OneDrive\Workspace\IA\ALPLASTIC\P6_Alplastic"

:: Exibe mensagem de inicialização
echo ========================================================
echo   INICIANDO SISTEMA ALPLASTIC (P6)
echo ========================================================
echo.
echo Diretorio atual: %CD%
echo.

:: Executa o script de inicialização do Python
:: Assume que o Python está no PATH do sistema, conforme ambiente simples descrito.
python run_app.py

:: Se o script terminar (o que não deve acontecer se o Streamlit estiver rodando), pausa para ver erros
if %errorlevel% neq 0 (
    echo.
    echo [ERRO] O sistema parou inesperadamente.
    pause
)
