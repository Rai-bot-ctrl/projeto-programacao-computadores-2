.\iniciar.bat@echo off
setlocal
cd /d "%~dp0"

set "PYTHON_CMD="
where py >nul 2>nul
if not errorlevel 1 (
    py -3 --version >nul 2>nul
    if not errorlevel 1 set "PYTHON_CMD=py -3"
)

if not defined PYTHON_CMD (
    where python >nul 2>nul
    if not errorlevel 1 (
        python --version >nul 2>nul
        if not errorlevel 1 set "PYTHON_CMD=python"
    )
)

if not defined PYTHON_CMD goto :python_nao_encontrado

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -c "import sys; raise SystemExit(sys.version_info < (3, 10))" >nul 2>nul
    if errorlevel 1 (
        echo Recriando o ambiente virtual...
        %PYTHON_CMD% -m venv --clear .venv
        if errorlevel 1 goto :erro
    )
) else (
    echo Criando o ambiente virtual...
    %PYTHON_CMD% -m venv .venv
    if errorlevel 1 goto :erro
)

".venv\Scripts\python.exe" -c "import fastapi, uvicorn, sqlalchemy, sqlmodel, jinja2, multipart" >nul 2>nul
if errorlevel 1 (
    echo Instalando as dependencias...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto :erro
)

echo Iniciando o servidor em http://127.0.0.1:8000/login
".venv\Scripts\python.exe" -m uvicorn app.main:app --reload
if errorlevel 1 goto :erro
exit /b 0

:python_nao_encontrado
echo Python 3.10 ou superior nao encontrado.
echo Instale o Python e habilite o launcher "py" ou adicione "python" ao PATH.
goto :erro

:erro
echo.
echo Nao foi possivel iniciar o servidor. Confira a mensagem acima.
pause
exit /b 1
