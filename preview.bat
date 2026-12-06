@echo off
rem Local preview of the workshop site. Run after editing build_notebook.py:  .\preview.bat
rem The preview keeps nothing in the browser, so a reload always shows the latest build.
cd /d "%~dp0"

echo [1/3] Writing the notebook from build_notebook.py ...
.venv\Scripts\python build_notebook.py || goto :fail

echo [2/3] Building the site ...
pushd preview
rem the build cache would otherwise skip applying preview\jupyter-lite.json
if exist .jupyterlite.doit.db del /q .jupyterlite.doit.db
..\.venv\Scripts\jupyter lite build --contents ..\content --output-dir ..\_build\preview-new >nul 2>&1 || (popd & goto :fail)
popd
robocopy _build\preview-new _build\preview /MIR /NFL /NDL /NJH /NJS /NP >nul

echo [3/3] Starting the local server ...
netstat -ano | findstr "127.0.0.1:8000" | findstr "LISTENING" >nul
if errorlevel 1 start "workshop preview server (close to stop)" /min .venv\Scripts\python -m http.server 8000 --bind 127.0.0.1 --directory _build\preview

echo.
echo Done. Open (or reload) this link:
echo   http://127.0.0.1:8000/notebooks/index.html?path=reactor_physics_one_neutron_at_a_time.ipynb
exit /b 0

:fail
echo.
echo Something failed - see the message above.
exit /b 1
