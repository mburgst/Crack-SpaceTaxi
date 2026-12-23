@echo off
rem Trainer code, stage, menu and docs: KickAssembler. Game source: 64tass. Packer: Dali.
pushd "%~dp0"
python build_trainerkit.py
set "RESULT=%ERRORLEVEL%"
popd
exit /b %RESULT%
