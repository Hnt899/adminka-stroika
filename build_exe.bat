@echo off
pip install pyinstaller
python -m PyInstaller --onefile --windowed --name StroiMaterialy --icon=images\icon.ico --add-data "images;images" --add-data "data;data" --add-data "database.sql;." main.py
echo Готово: dist\StroiMaterialy.exe
