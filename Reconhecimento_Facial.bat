@echo off
REM Script para executar o programa de Reconhecimento Facial
REM Duplo clique para abrir o programa

cd /d "%~dp0"
if exist "dist\Reconhecimento_Facial.exe" (
    dist\Reconhecimento_Facial.exe
) else (
    echo Erro: Arquivo executavel nao encontrado!
    echo Verifique se a pasta dist existe.
    pause
)

