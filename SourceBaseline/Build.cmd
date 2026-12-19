@echo off
setlocal
pushd "%~dp0"
if not defined SPACETAXI_64TASS set "SPACETAXI_64TASS=C:\C64\Tools\64tass-1.60.3243\64tass.exe"
if not exist "%SPACETAXI_64TASS%" (
  echo 64tass not found. Set SPACETAXI_64TASS to your 64tass.exe path.
  popd
  exit /b 1
)
if not exist build mkdir build
"%SPACETAXI_64TASS%" -i --cbm-prg -o build\SpaceTaxi-original-baseline.prg -l build\SpaceTaxi.labels --vice-labels -L build\SpaceTaxi.listing --line-numbers --map build\SpaceTaxi.map SpaceTaxi.asm
if errorlevel 1 (
  popd
  exit /b 1
)
if /i "%~1"=="/nopack" (
  popd
  exit /b 0
)
if not defined SPACETAXI_DALI set "SPACETAXI_DALI=C:\C64\Tools\dali035-win_x64\dali035.exe"
if not exist "%SPACETAXI_DALI%" (
  echo Dali not found. Set SPACETAXI_DALI, or use Build.cmd /nopack.
  popd
  exit /b 1
)
"%SPACETAXI_DALI%" --sfx 2064 --01 55 --cli -o build\SpaceTaxi-original-baseline-dali.prg build\SpaceTaxi-original-baseline.prg
set "SPACETAXI_BUILD_RESULT=%ERRORLEVEL%"
popd
exit /b %SPACETAXI_BUILD_RESULT%
