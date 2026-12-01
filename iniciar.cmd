@echo off
rem Atalho para subir o projeto pelo Docker, validar e abrir a interface (veja scripts\docker_up.ps1).
rem   iniciar.cmd             sobe, valida e abre http://localhost:8501
rem   iniciar.cmd -Parar      para os servicos (os modelos baixados ficam guardados)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\docker_up.ps1" %*
exit /b %ERRORLEVEL%
