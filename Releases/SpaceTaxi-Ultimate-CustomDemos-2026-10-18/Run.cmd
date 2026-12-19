@echo off
setlocal
pushd "%~dp0"
if errorlevel 1 exit /b 1
if not defined SPACETAXI_VICE set "SPACETAXI_VICE=C:\C64\Tools\GTK3VICE-3.10-win64\bin\x64sc.exe"
if not exist "%SPACETAXI_VICE%" (
  echo VICE not found: "%SPACETAXI_VICE%"
  echo Set SPACETAXI_VICE to your x64sc.exe or edit this script.
  popd
  pause
  exit /b 1
)
set "SPACETAXI_DISK=SpaceTaxi-Ultimate.d64"
if exist "build\SpaceTaxi-Ultimate.d64" set "SPACETAXI_DISK=build\SpaceTaxi-Ultimate.d64"
if not exist "%SPACETAXI_DISK%" (
  echo Missing SpaceTaxi-Ultimate.d64. Extract the complete release package first.
  popd
  pause
  exit /b 1
)
echo Loading Space Taxi from drive 8. The trainer menu opens before the title.
echo Joystick port 2: numeric keypad, with 0 as FIRE. Change this in VICE settings if needed.
echo Scores and optional custom demos use this D64; keep the folder writable.
"%SPACETAXI_VICE%" -default -pal -sidenginemodel 256 -sound -drive8type 1541 -drive8truedrive +trapdevice8 +autostart-handle-tde -autostart-delay 0 +autostart-delay-random -autostart-warp -attach8rw -keyset -joydev2 1 -autostart "%SPACETAXI_DISK%"
set "SPACETAXI_RUN_RESULT=%errorlevel%"
popd
exit /b %SPACETAXI_RUN_RESULT%
