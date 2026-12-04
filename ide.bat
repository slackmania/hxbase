@echo off
REM HxBase IDE inditasa (duplaklikk vagy: ide.bat forras.prg)
cd /d "%~dp0"
if "%~1"=="" (
  python -m hxbase ide
) else (
  python -m hxbase ide "%~1"
)
