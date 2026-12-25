@echo off
rem Creates/updates "<project name>.code-workspace" and opens it in VS Code.
rem The project name is the name of the folder two levels above this file.
setlocal
cd /d "%~dp0"

rem Pick a Python: project .venv, then Anaconda, then the py launcher, then PATH.
set "PY="
set "PYARGS="
if exist "%~dp0.venv\Scripts\python.exe" set "PY=%~dp0.venv\Scripts\python.exe"
if not defined PY if exist "%USERPROFILE%\anaconda3\python.exe" set "PY=%USERPROFILE%\anaconda3\python.exe"
if not defined PY (
    where py >nul 2>nul && (set "PY=py" & set "PYARGS=-3")
)
if not defined PY set "PY=python"

"%PY%" %PYARGS% "%~dp0project_paths.py" %*
if errorlevel 1 (
    echo.
    echo Something went wrong, see the message above.
    pause
)
