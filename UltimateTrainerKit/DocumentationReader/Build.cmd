@echo off
setlocal
pushd "%~dp0"
if not defined KICKASS set "KICKASS=C:\C64\Tools\Assembler\KickAssembler5\KickAss.jar"
if not defined SPACETAXI_DALI set "SPACETAXI_DALI=C:\C64\Tools\dali035-win_x64\dali035.exe"
if not exist build mkdir build
java -jar "%KICKASS%" SpaceTaxi-Docs.asm -o build\SpaceTaxi-Docs.prg -symbolfile -symbolfiledir build
if errorlevel 1 goto failed
"%SPACETAXI_DALI%" --sfx 2064 --01 55 --cli -o build\SpaceTaxi-Docs.dali.prg build\SpaceTaxi-Docs.prg
if errorlevel 1 goto failed
popd
exit /b 0
:failed
popd
exit /b 1
