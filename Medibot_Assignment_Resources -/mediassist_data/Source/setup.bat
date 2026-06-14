@echo off

echo ====================================
echo Creating Virtual Environment
echo ====================================

C:\Users\nagu1\AppData\Local\Programs\Python\Python313\python -m venv venv

echo ====================================
echo Activating Virtual Environment
echo ====================================

call venv\Scripts\activate

echo ====================================
echo Upgrading pip
echo ====================================

python -m pip install --upgrade pip

echo ====================================
echo Installing Requirements
echo ====================================

pip install -r requirements.txt

echo ====================================
echo Setup Complete
echo ====================================

pause