#!/usr/bin/env python3
"""Ověří XKB layout "csen" proti Windows definici Win/csen.klc, klávesu po klávese.

Pro každou klávesu z .klc simuluje přes libxkbcommon stisky v kombinacích
základ, Shift, AltGr, Shift+AltGr a Caps Lock (+ NumLock pro numerickou
čárku) a porovná vypsaný znak s očekáváním.

Použití (na Linuxu s libxkbcommon, např. Debian: balíček libxkbcommon0):
  python3 test_layout.py                 # layout se zkompiluje z nainstalovaných
                                         # souborů (~/.config/xkb, /usr/share/X11/xkb)
  python3 test_layout.py --keymap FILE   # otestuje hotový keymap (např. výstup
                                         # `xkbcomp -xkb`, tj. cestu přes Xorg)
  python3 test_layout.py --klc FILE      # jiná .klc definice

Ukončí se kódem 0, pokud vše odpovídá, jinak 1.
"""
import argparse
import ctypes
import ctypes.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("--klc", default=os.path.join(HERE, "..", "Win", "csen.klc"))
parser.add_argument("--keymap", help="hotový keymap v textovém formátu XKB")
parser.add_argument("--layout", default="csen")
args = parser.parse_args()

lib = ctypes.CDLL(ctypes.util.find_library("xkbcommon") or "libxkbcommon.so.0")
lib.xkb_context_new.restype = ctypes.c_void_p
lib.xkb_keymap_new_from_names.restype = ctypes.c_void_p
lib.xkb_keymap_new_from_names.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
lib.xkb_keymap_new_from_string.restype = ctypes.c_void_p
lib.xkb_keymap_new_from_string.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_int]
lib.xkb_state_new.restype = ctypes.c_void_p
lib.xkb_state_new.argtypes = [ctypes.c_void_p]
lib.xkb_state_unref.argtypes = [ctypes.c_void_p]
lib.xkb_state_update_key.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int]
lib.xkb_state_key_get_utf8.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_char_p, ctypes.c_size_t]


class RuleNames(ctypes.Structure):
    _fields_ = [(n, ctypes.c_char_p) for n in ("rules", "model", "layout", "variant", "options")]


ctx = lib.xkb_context_new(0)
if args.keymap:
    with open(args.keymap, "rb") as f:
        keymap = lib.xkb_keymap_new_from_string(ctx, f.read(), 1, 0)
else:
    names = RuleNames(b"evdev", b"pc105", args.layout.encode(), b"", b"")
    keymap = lib.xkb_keymap_new_from_names(ctx, ctypes.byref(names), 0)
if not keymap:
    sys.exit("CHYBA: keymap se nepodařilo zkompilovat (je layout nainstalovaný?)")

# Kódy evdev; scancody z .klc (sada 1) jsou pro tyto klávesy totožné, XKB přičítá 8.
EVDEV = {"SHIFT": 42, "ALTGR": 100, "CAPS": 58, "NUMLOCK": 69}
UP, DOWN = 0, 1


def typed(scancode, held=(), locked=()):
    state = lib.xkb_state_new(keymap)
    for key in locked:  # zámek se přepne stiskem a uvolněním
        lib.xkb_state_update_key(state, EVDEV[key] + 8, DOWN)
        lib.xkb_state_update_key(state, EVDEV[key] + 8, UP)
    for key in held:
        lib.xkb_state_update_key(state, EVDEV[key] + 8, DOWN)
    buf = ctypes.create_string_buffer(64)
    lib.xkb_state_key_get_utf8(state, scancode + 8, buf, len(buf))
    lib.xkb_state_unref(state)
    return buf.value.decode("utf-8")


def klc_char(token):
    token = token.rstrip("@")  # '@' značí mrtvou klávesu
    if token == "-1":
        return None
    return token if len(token) == 1 else chr(int(token, 16))


# Načtení sekce LAYOUT z .klc (UTF-16).
rows, sgcap = [], {}
in_layout = False
with open(args.klc, encoding="utf-16") as f:
    for line in f.read().splitlines():
        line = line.split("//")[0].strip()
        if line.startswith("LAYOUT"):
            in_layout = True
            continue
        if line.startswith(("KEYNAME", "DEADKEY", "LIGATURE", "DESCRIPTIONS")):
            in_layout = False
        if not in_layout or not line:
            continue
        fields = line.split()
        if fields[0] == "-1":  # řádek SGCap: znak pro Caps Lock bez Shiftu
            sgcap[rows[-1][0]] = klc_char(fields[3])
            continue
        # sloupce: základ, Shift, Ctrl, AltGr (Ctrl+Alt), Shift+AltGr
        rows.append((int(fields[0], 16), fields[1], fields[2], [klc_char(t) for t in fields[3:8]]))

checks = failures = 0


def expect(description, got, want):
    global checks, failures
    checks += 1
    if got != want:
        failures += 1
        print(f"CHYBA {description}: dostal {got!r}, očekáváno {want!r}")


for sc, vk, cap, (base, shift, _ctrl, altgr, shift_altgr) in rows:
    key = f"sc{sc:02x}/{vk}"
    if vk == "DECIMAL":  # numerická klávesnice: s NumLockem čárka
        expect(f"{key} NumLock", typed(sc, locked=["NUMLOCK"]), base)
        continue
    cap_bits = 0 if cap == "SGCap" else int(cap)  # 1 = Caps mění základ, 4 = Caps mění AltGr
    expect(f"{key}", typed(sc), base)
    expect(f"{key} Shift", typed(sc, ["SHIFT"]), shift)
    if altgr is not None:
        expect(f"{key} AltGr", typed(sc, ["ALTGR"]), altgr)
    if shift_altgr is not None:
        expect(f"{key} Shift+AltGr", typed(sc, ["SHIFT", "ALTGR"]), shift_altgr)
    if cap == "SGCap":
        want_caps = sgcap[sc]
    elif cap_bits & 1:
        want_caps = shift
    else:
        want_caps = base
    expect(f"{key} Caps", typed(sc, locked=["CAPS"]), want_caps)
    if cap_bits & 1:
        expect(f"{key} Caps+Shift", typed(sc, ["SHIFT"], ["CAPS"]), base)
    if altgr is not None:
        want = shift_altgr if (cap_bits & 4 and shift_altgr) else altgr
        expect(f"{key} Caps+AltGr", typed(sc, ["ALTGR"], ["CAPS"]), want)

print(f"{checks} kontrol, {failures} chyb ({len(rows)} kláves z {os.path.relpath(args.klc)})")
sys.exit(1 if failures else 0)
