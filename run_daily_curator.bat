@echo off
cd /d "C:\Users\Sharad\automation"
set PYTHONIOENCODING=utf-8
echo [%date% %time%] Starting GTA 6 Trending Reel Auto-Publisher >> "storage\daemon_logs.txt"
python curator_daemon.py --count 1 --publish >> "storage\daemon_logs.txt" 2>&1
echo [%date% %time%] Auto-Publisher Completed. >> "storage\daemon_logs.txt"
