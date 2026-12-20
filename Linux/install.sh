#!/usr/bin/env bash
# Instalace rozložení klávesnice "Czenglish" (XKB layout "csen") na Linuxu.
#
#   ./install.sh                      uživatelská instalace do ~/.config/xkb
#                                     (Wayland: GNOME, KDE Plasma 6.1+, Sway…)
#   sudo ./install.sh --system        systémová instalace do /usr/share/X11/xkb
#                                     (funguje i v X11: Xfce, Cinnamon, MATE…)
#   ./install.sh --uninstall          odinstalace uživatelské instalace
#   sudo ./install.sh --uninstall --system
#
# Skript je idempotentní: opakované spuštění layout aktualizuje.

set -euo pipefail

LAYOUT="csen"
DESCRIPTION="Česko-anglická (QWERTZ)"
BEGIN_MARK="<!-- ${LAYOUT}:begin -->"
END_MARK="<!-- ${LAYOUT}:end -->"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SYMBOLS_SRC="$SCRIPT_DIR/xkb/symbols/$LAYOUT"
REGISTRY_SRC="$SCRIPT_DIR/xkb/rules/evdev.xml"

mode="user"
action="install"

usage() {
    sed -n '2,11p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
}

die() { echo "Chyba: $*" >&2; exit 1; }
info() { echo "==> $*"; }

while [ $# -gt 0 ]; do
    case "$1" in
        --system) mode="system" ;;
        --user) mode="user" ;;
        --uninstall) action="uninstall" ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; die "neznámý parametr: $1" ;;
    esac
    shift
done

[ -f "$SYMBOLS_SRC" ] || die "chybí soubor $SYMBOLS_SRC"
[ -f "$REGISTRY_SRC" ] || die "chybí soubor $REGISTRY_SRC"

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

# Blok <layout> pro registraci, vyjmutý z xkb/rules/evdev.xml (jediný zdroj).
sed -n "/$BEGIN_MARK/,/$END_MARK/p" "$REGISTRY_SRC" > "$tmpdir/block.xml"
[ -s "$tmpdir/block.xml" ] || die "v $REGISTRY_SRC chybí blok mezi značkami $BEGIN_MARK a $END_MARK"

# Přepíše soubor obsahem z dočasného souboru a zachová práva i vlastníka.
replace_contents() {
    cat "$2" > "$1"
}

# Ověří, že XML je správně utvořené. Poškozený evdev.xml umí shodit GNOME Shell.
xml_is_valid() {
    if command -v xmllint > /dev/null 2>&1; then
        xmllint --noout "$1" 2> /dev/null
    elif command -v python3 > /dev/null 2>&1; then
        python3 -I -c 'import sys, xml.dom.minidom as m; m.parse(sys.argv[1])' "$1" 2> /dev/null
    else
        return 0
    fi
}

# Odebere náš blok z XML souboru (do souboru $2).
xml_strip() {
    awk -v b="$BEGIN_MARK" -v e="$END_MARK" '
        index($0, b) { skip = 1 }
        !skip        { print }
        index($0, e) { skip = 0 }
    ' "$1" > "$2"
}

# Přidá (nebo aktualizuje) registraci layoutu v XML souboru registru.
xml_register() {
    local file="$1"
    xml_strip "$file" "$tmpdir/stripped.xml"
    grep -q '</layoutList>' "$tmpdir/stripped.xml" \
        || die "$file neobsahuje </layoutList>, layout do něj nejde zaregistrovat"
    awk -v blockfile="$tmpdir/block.xml" '
        /<\/layoutList>/ && !done {
            while ((getline line < blockfile) > 0) print line
            done = 1
        }
        { print }
    ' "$tmpdir/stripped.xml" > "$tmpdir/new.xml"
    xml_is_valid "$tmpdir/new.xml" || die "úprava $file by vytvořila neplatné XML, soubor nechávám beze změny"
    replace_contents "$file" "$tmpdir/new.xml"
    info "zaregistrováno v $file"
}

xml_unregister() {
    local file="$1"
    grep -qF "$BEGIN_MARK" "$file" || return 0
    xml_strip "$file" "$tmpdir/new.xml"
    replace_contents "$file" "$tmpdir/new.xml"
    info "registrace odebrána z $file"
}

# Seznam layoutů v *.lst (čte ho např. LXQt nebo localectl).
lst_strip() {
    awk -v name="$LAYOUT" '
        /^!/ { section = $2 }
        !(section == "layout" && $1 == name) { print }
    ' "$1" > "$2"
}

lst_register() {
    local file="$1"
    lst_strip "$file" "$tmpdir/stripped.lst"
    awk -v line="$(printf '  %-15s %s' "$LAYOUT" "$DESCRIPTION")" '
        { print }
        /^! layout$/ { print line }
    ' "$tmpdir/stripped.lst" > "$tmpdir/new.lst"
    replace_contents "$file" "$tmpdir/new.lst"
    info "zaregistrováno v $file"
}

lst_unregister() {
    local file="$1"
    lst_strip "$file" "$tmpdir/new.lst"
    cmp -s "$file" "$tmpdir/new.lst" && return 0
    replace_contents "$file" "$tmpdir/new.lst"
    info "registrace odebrána z $file"
}

# Vypíše existující soubory, každý jen jednou (např. xorg.xml je odkaz na base.xml).
unique_files() {
    local f
    for f in "$@"; do
        if [ -e "$f" ]; then readlink -f "$f"; fi
    done | awk '!seen[$0]++'
}

# Ověří, že se layout dá zkompilovat (pokud je k dispozici xkbcli).
check_compile() {
    command -v xkbcli > /dev/null 2>&1 || return 0
    if xkbcli compile-keymap --layout "$LAYOUT" > /dev/null 2>&1; then
        info "kontrola: xkbcli layout úspěšně zkompiloval"
    else
        die "xkbcli layout '$LAYOUT' nezkompiloval, zkontrolujte instalaci"
    fi
}

user_install() {
    local dir="$1"
    install -D -m 644 "$SYMBOLS_SRC" "$dir/symbols/$LAYOUT"
    info "nainstalováno $dir/symbols/$LAYOUT"
    if [ -e "$dir/rules/evdev.xml" ]; then
        xml_register "$dir/rules/evdev.xml"
    else
        install -D -m 644 "$REGISTRY_SRC" "$dir/rules/evdev.xml"
        info "vytvořeno $dir/rules/evdev.xml"
    fi
    check_compile
    if [ "${XDG_SESSION_TYPE:-}" = "x11" ]; then
        echo
        echo "Upozornění: běžíte v X11 relaci. Uživatelskou instalaci X11 (Xorg) nenačítá,"
        echo "funguje jen pod Waylandem. Pro X11 použijte: sudo $0 --system"
    fi
}

user_uninstall() {
    local dir="$1"
    if [ -e "$dir/symbols/$LAYOUT" ]; then
        rm -f "$dir/symbols/$LAYOUT"
        info "odstraněno $dir/symbols/$LAYOUT"
    fi
    if [ -e "$dir/rules/evdev.xml" ]; then
        xml_unregister "$dir/rules/evdev.xml"
        # Soubor, ve kterém po odebrání nezůstala žádná položka, smažeme.
        if ! grep -q '<configItem' "$dir/rules/evdev.xml"; then
            rm -f "$dir/rules/evdev.xml"
            info "odstraněno prázdné $dir/rules/evdev.xml"
        fi
    fi
    rmdir "$dir/symbols" "$dir/rules" "$dir" 2> /dev/null || true
}

system_install() {
    local root="$1" f
    install -m 644 "$SYMBOLS_SRC" "$root/symbols/$LAYOUT"
    info "nainstalováno $root/symbols/$LAYOUT"
    while IFS= read -r f; do xml_register "$f"; done \
        < <(unique_files "$root/rules/evdev.xml" "$root/rules/base.xml")
    while IFS= read -r f; do lst_register "$f"; done \
        < <(unique_files "$root/rules/evdev.lst" "$root/rules/base.lst")
    check_compile
}

system_uninstall() {
    local root="$1" f
    if [ -e "$root/symbols/$LAYOUT" ]; then
        rm -f "$root/symbols/$LAYOUT"
        info "odstraněno $root/symbols/$LAYOUT"
    fi
    while IFS= read -r f; do xml_unregister "$f"; done \
        < <(unique_files "$root/rules/evdev.xml" "$root/rules/base.xml")
    while IFS= read -r f; do lst_unregister "$f"; done \
        < <(unique_files "$root/rules/evdev.lst" "$root/rules/base.lst")
}

if [ "$mode" = "user" ]; then
    [ "$(id -u)" -ne 0 ] || die "uživatelskou instalaci spouštějte bez sudo; pro systémovou použijte --system"
    target="${XDG_CONFIG_HOME:-$HOME/.config}/xkb"
    if [ "$action" = "install" ]; then
        user_install "$target"
    else
        user_uninstall "$target"
    fi
else
    target="${XKB_CONFIG_ROOT:-/usr/share/X11/xkb}"
    if [ ! -d "$target/symbols" ] || [ ! -d "$target/rules" ]; then
        die "$target nevypadá jako adresář XKB (chybí balíček xkb-data?)"
    fi
    [ -w "$target/symbols" ] || die "do $target nelze zapisovat, spusťte: sudo $0 --system"
    if [ "$action" = "install" ]; then
        system_install "$target"
    else
        system_uninstall "$target"
    fi
fi

echo
if [ "$action" = "install" ]; then
    echo "Hotovo. Odhlaste se a znovu přihlaste, pak přidejte rozložení \"$DESCRIPTION\":"
    echo "  GNOME:      Nastavení > Klávesnice > Vstupní zdroje > + > Čeština"
    echo "  KDE Plasma: Systémová nastavení > Klávesnice > Rozvržení > Přidat"
    echo "  Xfce:       Nastavení > Klávesnice > Rozložení > Přidat"
else
    echo "Hotovo. Rozložení odeberte i v nastavení prostředí a odhlaste se."
fi
