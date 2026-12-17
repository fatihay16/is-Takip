@echo off
setlocal
cd /d "%~dp0"

rem Bu test betigi mevcut dist klasorune ve mevcut EXE'ye DOKUNMAZ.
set "OUT=dist_onedir_test"
set "BUILD=build_onedir_test"
set "DATA_BACKUP=.onedir_test_data"
set "ICON_ABS=%CD%\%BUILD%\encumen.ico"

echo ============================================
echo  Imar Uygulamalari - ONEDIR TEST DERLEMESI
echo ============================================
echo Mevcut dist klasoru korunacak.
echo Test ciktisi: %OUT%\ImarUygulamalari\ImarUygulamalari.exe
echo.

for %%F in (encumen_qt.py encumen_qt_pencereler.py encumen_qt_sekmeler.py encumen_tema.py v11_gorsel.py v11_ikonlar.py v3_anasayfa.py encumen_kayit.py parsel_baslat.py parsel_sorgu_modulu.py ebys_ustyazi.py requirements.txt) do (
    if not exist "%%F" (
        echo HATA: %%F bulunamadi. Proje dosyalari eksik.
        pause
        exit /b 1
    )
)

where python >nul 2>nul
if not errorlevel 1 (
    set "PY=python"
) else (
    where py >nul 2>nul
    if errorlevel 1 (
        echo HATA: Python bulunamadi. Python 3 kurup PATH'e ekleyin.
        pause
        exit /b 1
    )
    set "PY=py"
)

%PY% --version
if errorlevel 1 (
    echo HATA: Python baslatilamadi.
    pause
    exit /b 1
)

echo.
echo [1/5] Mevcut veriler guvenceye aliniyor...
if not exist "%DATA_BACKUP%" mkdir "%DATA_BACKUP%"

if exist "dist\imar_kayitlari.db" (
    copy /y "dist\imar_kayitlari.db" "%DATA_BACKUP%\imar_kayitlari.db" >nul
) else if exist "imar_kayitlari.db" (
    copy /y "imar_kayitlari.db" "%DATA_BACKUP%\imar_kayitlari.db" >nul
)
if exist "dist\parsel_kayitlari.db" (
    copy /y "dist\parsel_kayitlari.db" "%DATA_BACKUP%\parsel_kayitlari.db" >nul
) else if exist "parsel_kayitlari.db" (
    copy /y "parsel_kayitlari.db" "%DATA_BACKUP%\parsel_kayitlari.db" >nul
)
if exist "dist\Sonuclar" xcopy "dist\Sonuclar" "%DATA_BACKUP%\Sonuclar" /E /I /H /Y >nul
if exist "dist\yedekler" xcopy "dist\yedekler" "%DATA_BACKUP%\yedekler" /E /I /H /Y >nul

echo.
echo [2/5] Gerekli kutuphaneler kontrol ediliyor...
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
    echo HATA: requirements.txt kutuphaneleri kurulamadi.
    echo Veri kopyalari %DATA_BACKUP% klasorunde korundu.
    pause
    exit /b 1
)
%PY% -m pip install --upgrade pyinstaller
if errorlevel 1 (
    echo HATA: PyInstaller kurulamadi.
    echo Veri kopyalari %DATA_BACKUP% klasorunde korundu.
    pause
    exit /b 1
)

echo.
echo [3/5] Yalnizca test derleme klasorleri hazirlaniyor...
if exist "%BUILD%" rmdir /s /q "%BUILD%"
if exist "%OUT%" rmdir /s /q "%OUT%"
mkdir "%BUILD%"

echo.
echo [4/5] ONEDIR paket olusturuluyor...
set "PYI_ARGS=--noconfirm --clean --onedir --windowed --name ImarUygulamalari --distpath %OUT% --workpath %BUILD%\work --specpath %BUILD% --paths . --hidden-import encumen_qt_pencereler --hidden-import encumen_qt_sekmeler --hidden-import encumen_tema --hidden-import v11_gorsel --hidden-import v11_ikonlar --hidden-import v3_anasayfa --hidden-import encumen_kayit --hidden-import parsel_baslat --hidden-import parsel_sorgu_modulu --hidden-import ebys_ustyazi"

rem Ikon dosyasini spec klasorune de koy; PyInstaller goreli yol aramasin.
if exist "encumen.ico" (
    copy /y "encumen.ico" "%BUILD%\encumen.ico" >nul
    %PY% -m PyInstaller %PYI_ARGS% --icon "%ICON_ABS%" --add-data "%ICON_ABS%;." encumen_qt.py
) else (
    echo UYARI: encumen.ico bulunamadi; simgesiz derleme yapiliyor.
    %PY% -m PyInstaller %PYI_ARGS% encumen_qt.py
)
if errorlevel 1 (
    echo.
    echo HATA: ONEDIR test derlemesi olusturulamadi.
    echo Mevcut dist klasoru ve veriler degistirilmedi.
    echo Veri kopyalari %DATA_BACKUP% klasorunde korundu.
    pause
    exit /b 1
)

echo.
echo [5/5] Veriler test klasorune kopyalaniyor...
if exist "%DATA_BACKUP%\imar_kayitlari.db" copy /y "%DATA_BACKUP%\imar_kayitlari.db" "%OUT%\ImarUygulamalari\imar_kayitlari.db" >nul
if exist "%DATA_BACKUP%\parsel_kayitlari.db" copy /y "%DATA_BACKUP%\parsel_kayitlari.db" "%OUT%\ImarUygulamalari\parsel_kayitlari.db" >nul
if exist "%DATA_BACKUP%\Sonuclar" xcopy "%DATA_BACKUP%\Sonuclar" "%OUT%\ImarUygulamalari\Sonuclar" /E /I /H /Y >nul
if exist "%DATA_BACKUP%\yedekler" xcopy "%DATA_BACKUP%\yedekler" "%OUT%\ImarUygulamalari\yedekler" /E /I /H /Y >nul

echo.
echo ============================================
echo  ONEDIR TEST DERLEMESI HAZIR!
echo  EXE: %OUT%\ImarUygulamalari\ImarUygulamalari.exe
echo  Mevcut dist klasorune dokunulmadi.
echo ============================================
echo.
echo Test EXE'sini yukaridaki konumdan acin.
echo Eski EXE'niz dist klasorunde aynen duruyor.
pause
endlocal
