@ECHO OFF
REM Instalace rozlozeni Czenglish pro Windows 95/98/Me.
REM Spustte poklepanim ze slozky, ve ktere je KBDCSEN.KBD a CSEN.REG.
IF NOT EXIST KBDCSEN.KBD GOTO CHYBA
IF NOT EXIST CSEN.REG GOTO CHYBA
COPY KBDCSEN.KBD %windir%\SYSTEM\KBDCSEN.KBD
REGEDIT CSEN.REG
ECHO.
ECHO Hotovo. Restartujte Windows a v Ovladacich panelech > Klavesnice > Jazyk
ECHO pridejte rozlozeni Cesko-anglicka (QWERTZ).
GOTO KONEC
:CHYBA
ECHO Chyba: v aktualni slozce chybi KBDCSEN.KBD nebo CSEN.REG.
:KONEC
PAUSE
