@echo off
setlocal
pushd "%~dp0"
if not defined SPACETAXI_VICE set "SPACETAXI_VICE=C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe"
if not exist build\SpaceTaxi-Ultimate.dali.prg call Assemble.cmd
if errorlevel 1 exit /b 1
"%SPACETAXI_VICE%" -default -pal -sidenginemodel 256 -sound -autostart build\SpaceTaxi-Ultimate.dali.prg
popd
