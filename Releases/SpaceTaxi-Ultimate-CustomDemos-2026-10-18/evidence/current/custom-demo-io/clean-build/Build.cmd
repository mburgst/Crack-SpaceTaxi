@echo off
setlocal
pushd "%~dp0"
if not defined SPACETAXI_64TASS set "SPACETAXI_64TASS=C:\C64\Tools\64tass-1.60.3243\64tass.exe"
if not defined SPACETAXI_DALI set "SPACETAXI_DALI=C:\C64\Tools\dali035-win_x64\dali035.exe"
if not defined SPACETAXI_C1541 set "SPACETAXI_C1541=C:\C64\Tools\GTK3VICE-3.10-win64\bin\c1541.exe"
if not exist "%SPACETAXI_64TASS%" goto missing_tass
if not exist "%SPACETAXI_DALI%" goto missing_dali
if not exist "%SPACETAXI_C1541%" goto missing_c1541
call Assemble.cmd
if errorlevel 1 goto failed
call DocumentationReader\Build.cmd
if errorlevel 1 goto failed
"%SPACETAXI_C1541%" -format "space taxi,st" d64 "build\SpaceTaxi-Ultimate.new.d64" -write "build\SpaceTaxi-Ultimate.dali.prg" "space taxi" -write "DocumentationReader\build\SpaceTaxi-Docs.dali.prg" "taxi docs" -write "TAXI-HISCORES.prg" "taxi-hiscores" -list
if errorlevel 1 goto failed
if not exist "build\SpaceTaxi-Ultimate.d64" goto install_disk
fc /b "build\SpaceTaxi-Ultimate.d64" "build\SpaceTaxi-Ultimate.new.d64" >nul
if errorlevel 2 goto failed
if not errorlevel 1 goto install_disk
set "previous_index=1"
:next_backup
if not exist "build\SpaceTaxi-Ultimate.previous-%previous_index%.d64" goto backup_disk
set /a previous_index+=1 >nul
goto next_backup
:backup_disk
copy /b "build\SpaceTaxi-Ultimate.d64" "build\SpaceTaxi-Ultimate.previous-%previous_index%.d64" >nul
if errorlevel 1 goto failed
echo Previous disk preserved as build\SpaceTaxi-Ultimate.previous-%previous_index%.d64
:install_disk
move /y "build\SpaceTaxi-Ultimate.new.d64" "build\SpaceTaxi-Ultimate.d64" >nul
if errorlevel 1 goto failed
echo.
echo Build complete: build\SpaceTaxi-Ultimate.dali.prg
echo Game disk:     build\SpaceTaxi-Ultimate.d64
echo Reader:        DocumentationReader\build\SpaceTaxi-Docs.dali.prg
echo Run.cmd will use this newly built disk.
popd
exit /b 0
:missing_tass
echo 64tass not found: "%SPACETAXI_64TASS%"
echo Set SPACETAXI_64TASS to your 64tass 1.60.3243 executable.
goto failed
:missing_dali
echo Dali not found: "%SPACETAXI_DALI%"
echo Set SPACETAXI_DALI to your Bitbreaker Dali 0.3.5 executable.
goto failed
:missing_c1541
echo c1541 not found: "%SPACETAXI_C1541%"
echo Set SPACETAXI_C1541 to your VICE c1541 executable.
:failed
echo Build failed.
popd
exit /b 1
