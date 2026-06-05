@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo   ООО «СтройМатериалы» — запуск
echo ========================================
echo.

where python >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Python не установлен на этом компьютере.
    echo.
    echo start.bat НЕ устанавливает Python — только библиотеки.
    echo.
    echo На экзамене без Python запускайте:
    echo   dist\StroiMaterialy.exe
    echo.
    pause
    exit /b 1
)

echo Python найден:
python --version
echo.
echo Установка библиотек из requirements.txt...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ОШИБКА] Не удалось установить библиотеки. Нужен интернет.
    pause
    exit /b 1
)

echo.
echo Запуск приложения...
python main.py %*
