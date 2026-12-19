@echo off
setlocal
pushd "%~dp0"
if not defined SPACETAXI_64TASS set "SPACETAXI_64TASS=C:\C64\Tools\64tass-1.60.3243\64tass.exe"
if not defined SPACETAXI_DALI set "SPACETAXI_DALI=C:\C64\Tools\dali035-win_x64\dali035.exe"
if not exist build mkdir build
"%SPACETAXI_64TASS%" -q -i --cbm-prg -o build\SpaceTaxi-Docs.prg -l build\SpaceTaxi-Docs.labels --vice-labels -L build\SpaceTaxi-Docs.listing --line-numbers --map build\SpaceTaxi-Docs.map SpaceTaxi-Docs.asm
if errorlevel 1 goto failed
"%SPACETAXI_DALI%" --sfx 2064 --01 55 --cli -o build\SpaceTaxi-Docs.dali.prg build\SpaceTaxi-Docs.prg
if errorlevel 1 goto failed
popd
exit /b 0
:failed
popd
exit /b 1
