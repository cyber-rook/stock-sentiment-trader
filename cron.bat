@echo off
cd /d "C:\Users\OMPRAKASH MURUGESAN\stock-sentiment-trader"
call venv\Scripts\activate.bat
python run_pipeline.py >> cron_log.txt 2>&1