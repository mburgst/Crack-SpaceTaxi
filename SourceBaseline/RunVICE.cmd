@echo off
setlocal
pushd "%~dp0"
if not defined SPACETAXI_VICE set "SPACETAXI_VICE=C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe"
if not exist build\SpaceTaxi-original-baseline-dali.prg (
  echo Build first with Build.cmd.
  popd
  exit /b 1
)
if not exist "%SPACETAXI_VICE%" (
  echo VICE not found. Set SPACETAXI_VICE to your x64sc.exe path.
  popd
  exit /b 1
)
if not exist build\SpaceTaxi-original-run.d64 (
  copy /b "..\Space_Taxi_(Original).d64" "build\SpaceTaxi-original-run.d64" >nul
  if errorlevel 1 (
    echo Could not create the working game disk.
    popd
    exit /b 1
  )
)
start "Space Taxi original source baseline" "%SPACETAXI_VICE%" -default -pal -8 "build\SpaceTaxi-original-run.d64" -autostartprgmode 1 -autostart "build\SpaceTaxi-original-baseline-dali.prg"
popd
