@echo off
echo =============================
echo   GENERANDO EJECUTABLE .EXE
echo =============================

echo.
echo Instalando dependencias...
echo.

py -m pip install --upgrade pip
py -m pip install tkcalendar reportlab pyinstaller psycopg2-binary Pillow

echo.
echo Limpiando builds anteriores...
echo.

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo.
echo Ejecutando PyInstaller...
echo.

py -m PyInstaller --clean --noconfirm main.spec

echo.
echo Copiando archivos de config...
echo.

if not exist dist (
    echo [ERROR] No se creó dist. Falló la compilación.
    pause
    goto :EOF
)

copy /Y config.ini dist\ >nul

echo.
echo Copiando recursos...
echo.

if not exist dist\recursos mkdir dist\recursos
copy /Y recursos\logo_club.ico dist\recursos\ >nul
copy /Y recursos\logo_club.jpg dist\recursos\ >nul

echo.
echo =============================
echo     COMPILACION COMPLETA
echo Ejecutable generado en dist\
echo =============================
pause
