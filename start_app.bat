@echo off

IF NOT EXIST "venv" (
    python -m venv venv
    
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) ELSE (
    call venv\Scripts\activate.bat
)

python app.py