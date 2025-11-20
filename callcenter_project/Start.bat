@echo off
setlocal

echo. =========================================================
echo. Iniciando o Sistema de Chamados (Django)
echo. =========================================================

:: --- 1. ATIVAR AMBIENTE VIRTUAL ---
if exist venv\Scripts\activate.bat (
    echo. Ativando o Ambiente Virtual...
    call venv\Scripts\activate
) else (
    echo. ERRO: Script de ativacao 'venv\Scripts\activate.bat' nao encontrado.
    echo. Tentando rodar sem venv (nao recomendado)...
)

:: --- 2. INICIAR O SERVIDOR ---
echo.
echo. Iniciando o servidor Django na porta 8000...
echo. Acesse: http://127.0.0.1:8000/chamados/
echo.
python manage.py runserver

endlocal
pause