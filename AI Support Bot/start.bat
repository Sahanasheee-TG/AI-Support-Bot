@echo off
echo Starting AI Customer Support Bot...
echo.

echo Installing Python dependencies...
cd backend
pip install -r requirements.txt

echo.
echo Starting Flask server...
python run.py