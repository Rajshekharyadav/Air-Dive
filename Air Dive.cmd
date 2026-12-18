@echo off
py -3.13 -c "import ctypes as c,sys; u=c.windll.user32; h=u.FindWindowW(None, 'Air Dive'); h and u.SetForegroundWindow(h); sys.exit(0 if h else 1)"
if not errorlevel 1 exit /b
start "" pyw -3.13 "%~dp0Air Dive.pyw"
