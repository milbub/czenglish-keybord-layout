# AGENTS.md

Pokyny pro AI agenty (a lidi), kteří v tomto repozitáři pracují.

## O projektu

"Czenglish" je vlastní česko-anglické rozložení klávesnice: písmena v české QWERTZ, horní řada s českou diakritikou (číslice přes Shift, US symboly přes AltGr/Option) a ostatní symboly na pozicích z US QWERTY. Podrobný popis pro uživatele je v [README.md](README.md). Repozitář nemá build systém ani závislosti, obsahuje jen definice rozložení pro tři platformy a jejich instalátory.

Dokumentace, komentáře a hlášky skriptů jsou **česky**. Commit zprávy jsou krátké, anglicky, malými písmeny (`add Mac version`, `update README`).

## Struktura

| Cesta | Co to je | Jak vzniká |
|---|---|---|
| `Win/csen.klc` | **zdroj pravdy** mapování znaků, definice pro Windows | Microsoft Keyboard Layout Creator (MSKLC) |
| `Win/csen/` | instalátor pro Windows (`setup.exe`, `.msi`, `CSEN.dll` pro jednotlivé architektury) | vygenerováno v MSKLC z `csen.klc` |
| `Win/*.jpg` | náhledy vrstev (základ, Shift, AltGr) použité v README | export z MSKLC |
| `Win/KeyboardVerify.log` | varování z ověření v MSKLC | MSKLC |
| `Mac/CSEN.bundle` | bundle rozložení pro macOS (`.keylayout`, ikona, plisty) | Ukelele |
| `Linux/xkb/symbols/csen` | XKB definice rozložení `csen` | ručně, podle `Win/csen.klc` |
| `Linux/xkb/rules/evdev.xml` | registrace layoutu pro nastavení prostředí (libxkbregistry) | ručně |
| `Linux/install.sh` | instalace/odinstalace na Linuxu (uživatelská i systémová) | ručně |
| `Linux/test_layout.py` | test: porovná linuxový layout s `Win/csen.klc` klávesu po klávese | ručně |

## Důležitá pravidla

- **Binárky a generované soubory neupravujte ručně.** `Win/csen/**` (DLL, MSI, EXE), `.icns` a JPG náhledy vznikají v MSKLC/Ukelele, které běží jen na Windows/macOS. Když se změní mapování, upozorněte uživatele, že je musí přegenerovat.
- **`Win/csen.klc` je UTF-16 LE s CRLF.** Při úpravě kódování a konce řádků zachovejte, jinak ho MSKLC nenačte. Čtení: `iconv -f UTF-16 -t UTF-8 Win/csen.klc`.
- **Změna mapování se týká všech platforem.** Upravte `Win/csen.klc`, `.keylayout` v `Mac/CSEN.bundle`, `Linux/xkb/symbols/csen` i sekci „Detailně“ v README, pak spusťte linuxový test (níže).
- Soubor `.keylayout` je XML 1.1 z Ukelele a obsahuje i tabulku akcí pro mrtvé klávesy. Pokud ho musíte upravit ručně, měňte jen konkrétní `<key>` záznamy a zachovejte strukturu.

## Mapování (podle `Win/csen.klc`)

Úrovně: základ / Shift / AltGr / Shift+AltGr.

- Horní řada `1`–`0`: `! ě š č ř ž ý á í é`, se Shiftem číslice, s AltGr `! @ # $ % ^ & * ( )`. Caps Lock dává velká písmena s diakritikou (`Ě Š Č…`), Shift pořád číslice (ve Windows `SGCap`).
- `-` `_` / AltGr `–` (en dash), `=` `+` / AltGr `−` (U+2212), `` ` `` `~` / AltGr `°`.
- AltGr na písmenech: `E` → `€`, `T` → `ť`/`Ť`, `D` → `ď`/`Ď`, `N` → `ň`/`Ň`, `O` → `ó`/`Ó`.
- `[` `{` / AltGr `ú`/`Ú`, `]` `}` / AltGr `×`, `;` `:` / AltGr `ů`/`Ů`, `'` `"`, `\` `|`, `,` `<`, `.` `>`, `/` `?`.
- Klávesa vedle levého Shiftu (ISO, `<LSGT>` / `OEM_102`) dává `\` `|`. Desetinná klávesa na numerické klávesnici dává `,`.

## Známé rozdíly mezi platformami

Varianta pro macOS se od Windows/Linuxu v několika bodech liší. Nejsou to chyby Linuxu, ale před sjednocováním se zeptejte uživatele, která verze je správná:

- `€` je na macOS na `Option+R`, ve Windows a Linuxu na `AltGr+E`.
- Velká `Ť Ď Ó Ú Ů Ň` jsou na macOS přes `Caps Lock + Option`. `Shift+Option` tam dává typografické znaky z US layoutu (`™`, `¬ • ≠ £ ◊ † ¶ ÷ « »` na horní řadě a další).
- macOS má navíc `ß` (`Option+S`), `‘ ’` / `“ ”` (`Option`/`Shift+Option` + `H`/`J`), `…`, `‹ ›` a nedělitelnou mezeru na `Option+Mezerník`.

## Linux: jak je to postavené

- Layout se jmenuje `csen` (shodně s `CSEN` ve Windows a na macOS). Popis „Česko-anglická (QWERTZ)“, jazyk `ces`, země `CZ`.
- V `symbols/csen` musí zůstat sekce označená `default`. libxkbcommon < 1.9 (Debian 13 má 1.7) bez ní layout v `~/.config/xkb` nenajde.
- Caps Lock na horní řadě a na `[`/`;` s AltGr nevyžaduje speciální typy kláves. Funguje díky standardnímu převodu na velká písmena v XKB (modifikátor Lock typ nespotřebuje), stejně jako u systémového `cz`.
- Pravý Alt = AltGr přes `include "level3(ralt_switch)"`, desetinná čárka přes `include "kpdl(commaoss)"`.
- `install.sh` má dva režimy:
  - **uživatelský** (výchozí, bez sudo) zapisuje do `${XDG_CONFIG_HOME:-~/.config}/xkb`. Načítají ho jen klienti libxkbcommon, tedy Wayland (GNOME, KDE Plasma 6.1+, Sway). Nastavení GNOME a KDE layout uvidí díky libxkbregistry.
  - **systémový** (`sudo ./install.sh --system`) zapisuje do `/usr/share/X11/xkb`: soubor `symbols/csen` a registraci v `rules/{evdev,base}.{xml,lst}`. Funguje i pro Xorg. Soubory v `rules/` patří balíčku `xkb-data`, takže po jeho aktualizaci registrace zmizí a skript je potřeba spustit znovu.
- Blok `<layout>` mezi značkami `<!-- csen:begin -->` a `<!-- csen:end -->` v `Linux/xkb/rules/evdev.xml` je jediný zdroj registrace. `install.sh` ho vkládá do cizích XML souborů a podle značek ho zase odebírá, proto značky neměňte. Výsledné XML skript před zápisem ověří (`xmllint` nebo `python3`), protože poškozený `evdev.xml` umí shodit GNOME Shell.
- Skript je idempotentní a po odinstalaci vrací soubory `xkb-data` bajt po bajtu do původního stavu. Při úpravách to zachovejte.
- Ověřené prostředí: Debian 13 (xkb-data 2.42, libxkbcommon 1.7.0).

## Ověření změn

Na Linuxu, po instalaci:

```bash
python3 Linux/test_layout.py
```

Na macOS nebo Windows přes Docker (Debian 13). Test pokryje libxkbcommon (Wayland) i `xkbcomp` (Xorg):

```bash
docker run --rm -v "$PWD":/repo:ro debian:trixie bash -c '
  set -e
  apt-get update -qq && apt-get install -y -qq --no-install-recommends libxkbcommon0 python3 x11-xkb-utils >/dev/null
  cp -r /repo /tmp/r && cd /tmp/r/Linux
  ./install.sh --system > /dev/null
  python3 test_layout.py
  echo "xkb_keymap { xkb_keycodes { include \"evdev+aliases(qwerty)\" }; xkb_types { include \"complete\" }; xkb_compat { include \"complete\" }; xkb_symbols { include \"pc+csen+inet(evdev)\" }; };" \
    | xkbcomp -w 0 -xkb - /tmp/x11.xkb
  python3 test_layout.py --keymap /tmp/x11.xkb'
```

Obě kontroly musí skončit `0 chyb`. Úpravy `install.sh` zkontrolujte přes `shellcheck` a vyzkoušejte uživatelskou instalaci pod běžným uživatelem (ne rootem): instalaci, opakovanou instalaci, sloučení s existujícím `~/.config/xkb/rules/evdev.xml` a odinstalaci.

`setxkbmap` uvnitř Xvfb v Dockeru nenačte žádný layout (ani systémový `cz`), proto Xorg ověřujte přes `xkbcomp` jako výše.
