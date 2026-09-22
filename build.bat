@echo off

echo ========================================
echo   Google Drive Backup - Build
echo ========================================
echo.

echo Verificando Python...

python --version

if errorlevel 1 (
    echo.
    echo ERRO: Python nao encontrado.
    echo Instale o Python antes de continuar.
    pause
    exit /b 1
)

echo.

echo Instalando/atualizando PyInstaller...

python -m pip install --upgrade pyinstaller

if errorlevel 1 (
    echo.
    echo ERRO ao instalar o PyInstaller.
    pause
    exit /b 1
)

echo.

echo Limpando arquivos anteriores...

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo.

echo Gerando executavel...

python -m PyInstaller ^
    --onefile ^
    --windowed ^
    --name GoogleDriveBackup ^
    app.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo ERRO: Falha ao gerar o executavel.
    echo ========================================
    echo.
    pause
    exit /b 1
)

echo.

echo ========================================
echo Executavel criado com sucesso!
echo ========================================
echo.

echo Arquivo:
echo dist\GoogleDriveBackup.exe

echo.

pause