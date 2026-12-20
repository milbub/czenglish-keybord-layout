# "Czenglish" rozložení klávesnice

Moje vlastní rozložení klávesnice pro Windows, macOS a Linux. Vzniklo na základě situací, kdy člověk střídá češtinu, angličtinu a technický zápis, ale nechce mezi tím neustále přepínat. Zároveň jsem od malička zvyklý na rozložení QWERTZ ve smyslu polohy Z a Y, snahu o přeučení se na QWERTY jsem jednou pro vždy vzdal, nejsem toho schopen, i když se jedná jen o dvě hloupé klávesy.

## Základní myšlenka

- **písmenná část** zůstává česká v uspořádání QWERTZ,
- **české diakritické znaky** a **číslice** v horní řadě zůstávají taktéž jako na české QWERTZ,
- **symboly mimo "českou textovou část"** se chovají jako na EN-US QWERTY.

## Detailně

Samotné rozložení je poskládané takto:

- **písmenná část** -> česká QWERTZ,
- **řádek s číslicemi**:
    1. **výchozí stav**: české znaky s diakritikou,
    2. **Shift**: číslice,
    3. **AltGr/Option**: symboly jako na EN-US klávesnici,
- **symboly mimo písmennou část a numerický řádek** -> jako na EN-US klávesnici,
- **výjímky**:
    - `ú`: na pozici jako v CZ QWERTZ, aktivováno přes **AltGr/Option**,
    - `ů`: na pozici jako v CZ QWERTZ, aktivováno přes **AltGr/Option**,
    - `ť`: na pozici klávey `T`, aktivováno přes **AltGr/Option**,
    - `ď`: na pozici klávey `D`, aktivováno přes **AltGr/Option**,
    - `ň`: na pozici klávey `N`, aktivováno přes **AltGr/Option**,
    - `ó`: na pozici klávey `O`, aktivováno přes **AltGr/Option**.

## Náhled rozložení

Níže jsou přiložené náhledy z Windows varianty. Logika rozložení je stejná i pro macOS a Linux.

<figure style="text-align: center;">
    <figcaption>Obr. 1: Základní vrstva</figcaption>
    <img src="Win/CSEN.jpg" alt="Základní vrstva rozložení">
</figure>

<figure style="text-align: center;">
    <figcaption>Obr. 2: Shift vrstva</figcaption>
    <img src="Win/CSENShft.jpg" alt="Shift vrstva rozložení">
</figure>

<figure style="text-align: center;">
    <figcaption>Obr. 3: AltGr vrstva</figcaption>
    <img src="Win/CSENAltGr.jpg" alt="AltGr vrstva rozložení">
</figure>

## V čem se liší od běžných rozložení

### Oproti CZ QWERTZ

Proti klasickému českému QWERTZ zůstává zachované rozložení písmen i česká logika diakritiky. Největší rozdíl je v symbolových klávesách: závorky, apostrof, uvozovky, lomítka, zpětné lomítko, svislítko, čárka, tečka a další znaky jsou rozmístěné po anglicku. Díky tomu je rozložení výrazně příjemnější při psaní kódu nebo technického textu.

### Oproti CZ QWERTY

Proti českému QWERTY se toto rozložení vrací k české variantě QWERTZ, takže `Z` je nahoře a `Y` dole. Zároveň ale stejně jako výše opouští klasické české umístění řady symbolů a přesouvá je na pozice známé z US klávesnice.

### Oproti US QWERTY

Oproti americkému US QWERTY se naopak zachovává český základ pro psaní textu:

- písmena jsou v uspořádání QWERTZ,
- horní řada nese české znaky s diakritikou,
- doplňkové české znaky jsou dostupné přes AltGr/Option,
- symboly na numerické řadě je nutno psát přes AltGr/Option,
- číslice je nutno psát přes Shift.

# Obsah projektu

Projekt obsahuje čtyři samostatné varianty stejné myšlenky:

- Windows varianta je definovaná v souboru `Win/csen.klc` a byla vytvořena v Microsoft Keyboard Layout Creator.
- Windows 95/98/Me varianta je ve složce `Win9x/`; vzniká převodem `Win/csen.klc` nástrojem [klc2kbd](https://github.com/BulbulatorMacher/klc2kbd).
- macOS varianta je uložená jako bundle `Mac/CSEN.bundle`; samotný soubor `.keylayout` byl vytvořen a upravován v nástroji Ukelele.
- Linux varianta je XKB rozložení `csen` ve složce `Linux/`; mapování znaků odpovídá Windows variantě.

## Instalace ve Windows

Hotový instalační balíček je ve složce `Win/csen/`. Funguje na Windows 2000 a novějších, 32bitových i 64bitových. Pro Windows 95, 98 a Me je samostatná verze, viz další kapitola.

1. Otevřete složku `Win/csen`.
2. Spusťte `setup.exe`.
3. Dokončete instalaci. Pokud si Windows vyžádají oprávnění správce, instalaci potvrďte.
4. Po instalaci přepněte rozložení kláves zkratkou `Win + Space`.
5. Pokud se nové rozložení neobjeví hned, odhlaste se a přihlaste znovu, případně restartujte počítač.

Pokud by z nějakého důvodu nešlo použít `setup.exe`, ve stejné složce jsou i odpovídající `.msi` balíčky pro jednotlivé architektury.

## Instalace ve Windows 95/98/Me

Verze pro Windows 95, 98 a Me je ve složce `Win9x/`. Oproti ostatním variantám v ní chybí znaky `−` (AltGr + `=`) a `€` (AltGr + `E`). Windows 9x neznají Unicode, proto rozložení správně funguje jen v české (středoevropské) verzi Windows. Na skutečných Windows 9x zatím nebylo vyzkoušené.

1. Zkopírujte soubory `KBDCSEN.KBD`, `CSEN.REG` a `INSTALUJ.BAT` ze složky `Win9x` na počítač s Windows 9x, například na disketu.
2. Spusťte `INSTALUJ.BAT`. Ten zkopíruje `KBDCSEN.KBD` do `C:\WINDOWS\SYSTEM` a zapíše rozložení do registru. Ručně uděláte totéž zkopírováním souboru a poklepáním na `CSEN.REG`.
3. Restartujte Windows.
4. V `Ovládací panely > Klávesnice > Jazyk` vyberte češtinu, klikněte na `Vlastnosti` a zvolte rozložení `Česko-anglická (QWERTZ)`.

Odinstalace: v Ovládacích panelech vraťte původní rozložení, v editoru registru smažte klíč `HKEY_LOCAL_MACHINE\System\CurrentControlSet\Control\Keyboard Layouts\00CE0405` a smažte soubor `C:\WINDOWS\SYSTEM\KBDCSEN.KBD`.

## Instalace v macOS

Varianta pro macOS je v repozitáři uložená jako hotový bundle vytvořený v Ukelele. Pro běžné používání Ukelele nepotřebujete; hodí se hlavně tehdy, pokud byste chtěli rozložení dál upravovat.

1. Zkopírujte `Mac/CSEN.bundle` do `~/Library/Keyboard Layouts` pro aktuálního uživatele.
2. Pokud má být rozložení dostupné pro všechny uživatele systému, zkopírujte bundle místo toho do `/Library/Keyboard Layouts`.
3. Odhlaste se a znovu přihlaste, případně restartujte macOS.
4. Otevřete `Nastavení systému > Klávesnice > Zdroje vstupu`.
5. Přidejte nové rozložení `Česko-anglická (QWERTZ)`.

Pokud si chcete rozložení pro macOS prohlédnout nebo upravit, otevřete příslušný `.keylayout` soubor v Ukelele a z něj znovu vyexportujte bundle.

## Instalace v Linuxu

Linuxová varianta je standardní XKB rozložení s názvem `csen`, takže nepotřebuje žádné další programy a funguje v X11 i ve Waylandu. Je odzkoušená na Debianu 13 (Trixie). Měla by fungovat i v ostatních distribucích s balíčkem `xkb-data` / `xkeyboard-config`, například v Ubuntu nebo Fedoře.

Instalaci obstarává skript `Linux/install.sh`, který umí dva režimy:

| Režim | Příkaz | Kam instaluje | Kdy použít |
|---|---|---|---|
| uživatelský (doporučený) | `./install.sh` | `~/.config/xkb` | relace ve Waylandu: GNOME (výchozí v Debianu 13), KDE Plasma 6.1+, Sway apod. |
| systémový | `sudo ./install.sh --system` | `/usr/share/X11/xkb` | relace v X11 (Xfce, Cinnamon, MATE, LXQt, GNOME na Xorg) nebo pro všechny uživatele systému |

Uživatelský režim nepotřebuje práva správce a aktualizace systému ho nepřepíšou. X11 (Xorg) ale uživatelský adresář nenačítá, proto pro X11 relace slouží systémový režim. Pokud nevíte, jakou relaci máte, zjistíte to příkazem `echo $XDG_SESSION_TYPE`.

1. Stáhněte repozitář a přejděte do složky `Linux`.
2. Spusťte instalaci (uživatelskou, případně systémovou s `sudo` a `--system`).
3. Odhlaste se a znovu přihlaste.
4. Přidejte rozložení `Česko-anglická (QWERTZ)`:
    - **GNOME**: `Nastavení > Klávesnice > Vstupní zdroje > Přidat vstupní zdroj > Čeština`,
    - **KDE Plasma**: `Systémová nastavení > Klávesnice > Rozvržení > Přidat rozvržení`,
    - **Xfce**: `Nastavení > Klávesnice > Rozložení > Přidat` (nejdřív vypněte používání výchozího nastavení systému),
    - **Sway**: do konfigurace přidejte `input type:keyboard xkb_layout csen`.
5. V GNOME se mezi rozloženími přepíná zkratkou `Super + Mezerník`, v ostatních prostředích podle jejich nastavení. Roli AltGr/Option plní pravý `Alt`.

Poznámky:

- Odinstalace: `./install.sh --uninstall`, případně `sudo ./install.sh --uninstall --system`. Rozložení pak odeberte i v nastavení prostředí.
- Systémová instalace zapisuje registraci rozložení do souborů balíčku `xkb-data`. Ten se v Debianu aktualizuje prakticky jen při přechodu na novou verzi distribuce. Po takové aktualizaci rozložení ze seznamu zmizí, stačí znovu spustit `sudo ./install.sh --system`. Uživatelské instalace se to netýká.
- Pokud ještě nemáte adresář `~/.config/xkb`, jde uživatelská instalace provést i ručně příkazem `cp -r Linux/xkb ~/.config/`.

## Soubory v repozitáři

- `Win/csen.klc` je zdrojová definice pro Windows.
- `Win/csen/` obsahuje hotový instalační balíček pro Windows.
- `Win9x/KBDCSEN.KBD` je rozložení pro Windows 95/98/Me, `Win9x/CSEN.REG` a `Win9x/INSTALUJ.BAT` slouží k jeho instalaci.
- `Win9x/build.py` vytváří verzi pro Windows 95/98/Me z `Win/csen.klc`.
- `Mac/CSEN.bundle` obsahuje hotové rozložení pro macOS.
- `Linux/xkb/symbols/csen` je definice rozložení pro Linux (XKB).
- `Linux/xkb/rules/evdev.xml` registruje rozložení, aby ho nabízelo nastavení prostředí.
- `Linux/install.sh` je instalační skript pro Linux.
- `Linux/test_layout.py` ověřuje linuxové rozložení proti `Win/csen.klc`.

# Pro koho to dává smysl (podle AI)

Tohle rozložení dává největší smysl člověku, který:

- pravidelně píše česky i anglicky,
- používá české QWERTZ,
- ale nechce při práci přicházet o pohodlí amerického rozmístění symbolů.

Pokud jste si někdy říkali, že česká klávesnice je skvělá na text, ale US je výrazně praktičtější na vše okolo, přesně tohle je pokus vzít si z obou to užitečné.
