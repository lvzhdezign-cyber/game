@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo Building exe...
pyinstaller --onefile --noconsole --name "CosmicDefender" --icon=NONE main.py

echo.
echo Done! Check the "dist" folder for CosmicDefender.exe
pause
