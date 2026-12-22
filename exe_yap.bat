@echo off
setlocal EnableExtensions
cd /d "%~dp0"

set "DATA_BACKUP=%CD%\.exe_build_data"
set "APP_DIST=%CD%\dist\ImarUygulamalari"

echo ============================================
echo  Imar Uygulamalari - Kucuk ONEDIR EXE
echo ============================================
echo.

rem Gerekli proje dosyalarini kontrol et.
for %%F in (encumen_qt.py encumen_qt_pencereler.py encumen_qt_sekmeler.py encumen_tema.py v11_gorsel.py v11_ikonlar.py v3_anasayfa.py encumen_kayit.py parsel_baslat.py parsel_sorgu_modulu.py ebys_ustyazi.py tkgm_kopru\kopru.py requirements.txt) do (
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
        echo HATA: Python bulunamadi. Python 3.11 kurulu olmali.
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
if exist "dist\imar_kayitlari.db" copy /y "dist\imar_kayitlari.db" "%DATA_BACKUP%\imar_kayitlari.db" >nul
if exist "dist\parsel_kayitlari.db" copy /y "dist\parsel_kayitlari.db" "%DATA_BACKUP%\parsel_kayitlari.db" >nul
if exist "dist\ImarUygulamalari\imar_kayitlari.db" copy /y "dist\ImarUygulamalari\imar_kayitlari.db" "%DATA_BACKUP%\imar_kayitlari.db" >nul
if exist "dist\ImarUygulamalari\parsel_kayitlari.db" copy /y "dist\ImarUygulamalari\parsel_kayitlari.db" "%DATA_BACKUP%\parsel_kayitlari.db" >nul
if exist "dist\Sonuclar" xcopy "dist\Sonuclar" "%DATA_BACKUP%\Sonuclar" /E /I /H /Y >nul
if exist "dist\yedekler" xcopy "dist\yedekler" "%DATA_BACKUP%\yedekler" /E /I /H /Y >nul
if exist "dist\ImarUygulamalari\Sonuclar" xcopy "dist\ImarUygulamalari\Sonuclar" "%DATA_BACKUP%\Sonuclar" /E /I /H /Y >nul
if exist "dist\ImarUygulamalari\yedekler" xcopy "dist\ImarUygulamalari\yedekler" "%DATA_BACKUP%\yedekler" /E /I /H /Y >nul

echo.
echo [2/5] Kutuphaneler kuruluyor...
%PY% -m pip install --upgrade pip
if errorlevel 1 goto :fail
%PY% -m pip install -r requirements.txt
if errorlevel 1 goto :fail
%PY% -m pip install --upgrade pyinstaller
if errorlevel 1 goto :fail

echo.
echo [3/5] Eski derleme klasoru temizleniyor...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist buildspec rmdir /s /q buildspec

echo.
echo [4/5] ONEDIR EXE derleniyor...
set "PYI_ARGS=--noconfirm --clean --onedir --windowed --name ImarUygulamalari --distpath dist --workpath build --specpath buildspec --paths . --hidden-import encumen_qt_pencereler --hidden-import encumen_qt_sekmeler --hidden-import encumen_tema --hidden-import v11_gorsel --hidden-import v11_ikonlar --hidden-import v3_anasayfa --hidden-import encumen_kayit --hidden-import parsel_baslat --hidden-import parsel_sorgu_modulu --hidden-import tkgm_kopru --hidden-import tkgm_kopru.kopru --hidden-import ebys_ustyazi"

rem Uygulama simgesi: depo kokundeki encumen.ico dosyasinin mutlak yolu kullanilir.
if not exist "%CD%\encumen.ico" (
    echo HATA: encumen.ico bulunamadi. Simge dosyasi olmadan derleme baslatilmadi.
    goto :fail
)
%PY% -m PyInstaller %PYI_ARGS% --icon "%CD%\encumen.ico" encumen_qt.py
if errorlevel 1 goto :fail

echo.
echo [5/5] TKGM eklentisi, yardimci dosyalar ve veriler kopyalaniyor...
if exist "tkgm_chrome_eklenti" xcopy "tkgm_chrome_eklenti" "%APP_DIST%\tkgm_chrome_eklenti" /E /I /H /Y >nul
if exist "mahalle" copy /y "mahalle" "%APP_DIST%\mahalle" >nul

if exist "%DATA_BACKUP%\imar_kayitlari.db" (
    copy /y "%DATA_BACKUP%\imar_kayitlari.db" "%APP_DIST%\imar_kayitlari.db" >nul
) else if exist "imar_kayitlari.db" (
    copy /y "imar_kayitlari.db" "%APP_DIST%\imar_kayitlari.db" >nul
)
if exist "%DATA_BACKUP%\parsel_kayitlari.db" (
    copy /y "%DATA_BACKUP%\parsel_kayitlari.db" "%APP_DIST%\parsel_kayitlari.db" >nul
) else if exist "parsel_kayitlari.db" (
    copy /y "parsel_kayitlari.db" "%APP_DIST%\parsel_kayitlari.db" >nul
)
if exist "%DATA_BACKUP%\Sonuclar" (
    xcopy "%DATA_BACKUP%\Sonuclar" "%APP_DIST%\Sonuclar" /E /I /H /Y >nul
) else if exist "Sonuclar" (
    xcopy "Sonuclar" "%APP_DIST%\Sonuclar" /E /I /H /Y >nul
)
if exist "%DATA_BACKUP%\yedekler" (
    xcopy "%DATA_BACKUP%\yedekler" "%APP_DIST%\yedekler" /E /I /H /Y >nul
) else if exist "yedekler" (
    xcopy "yedekler" "%APP_DIST%\yedekler" /E /I /H /Y >nul
)

if exist "%DATA_BACKUP%" rmdir /s /q "%DATA_BACKUP%"

echo.
echo ============================================
echo  BASARILI!
echo  EXE: dist\ImarUygulamalari\ImarUygulamalari.exe
echo  Dagitim: dist\ImarUygulamalari klasorunun TAMAMI
echo ============================================
echo.
echo NOT: Sadece EXE dosyasini degil, ImarUygulamalari klasorunun tamamini tasiyin.
echo TKGM Chrome eklentisi tkgm_chrome_eklenti klasorundedir.
pause
endlocal
exit /b 0

:fail
echo.
echo HATA: Derleme basarisiz. Eski veriler .exe_build_data klasorunde korunuyor.
pause
endlocal
exit /b 1
