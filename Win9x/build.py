#!/usr/bin/env python3
"""Sestaví verzi rozložení pro Windows 95/98/Me ze zdrojové definice Win/csen.klc.

Ve složce Win9x vytvoří:
  KBDCSEN.KBD   rozložení ve formátu Windows 9x (generuje nástroj klc2kbd)
  CSEN.REG      registrace rozložení v registru (REGEDIT4)
  INSTALUJ.BAT  instalace poklepáním: zkopíruje KBD do C:\\WINDOWS\\SYSTEM a naimportuje REG

Rozdíly oproti Win/csen.klc:
  - vynechané znaky − (U+2212) a € (U+20AC),
  - LOCALEID 00CE0405, aby nekolidoval se standardními českými layouty (0000–0002),
  - Caps+Shift na horní řadě dává číslici (u kláves SGCap; klc2kbd by jinak dal
    velké písmeno s diakritikou).

Windows 9x neznají Unicode: rozložení pracuje v kódové stránce CP1250 a správně
funguje jen v české (středoevropské) verzi Windows 9x.

Použití:
  python3 Win9x/build.py            sestaví klc2kbd (potřebuje git a kompilátor C++11),
                                    vygeneruje soubory a ověří je
  python3 Win9x/build.py --check    jen ověří uložené soubory proti Win/csen.klc
  python3 Win9x/build.py --klc2kbd CESTA   použije už sestavený klc2kbd
"""
import argparse
import os
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_KLC = os.path.join(HERE, "..", "Win", "csen.klc")

LOCALE_ID = "00CE0405"  # xxxxyyyy: 0405 = čeština, 00CE = varianta ("Czech-English")
LAYOUT_ID = "00CE"      # "layout id" v registru, musí být v systému jedinečné
KBD_FILE = "KBDCSEN.KBD"
REG_FILE = "CSEN.REG"
BAT_FILE = "INSTALUJ.BAT"
LAYOUT_TEXT = "Česko-anglická (QWERTZ)"
CODEPAGE = "cp1250"
OMITTED = {0x2212, 0x20AC}  # − a €: ve Windows 9x nepotřebujeme (− navíc v CP1250 není)

KLC2KBD_REPO = "https://github.com/BulbulatorMacher/klc2kbd.git"
KLC2KBD_COMMIT = "7e9828dff8d6a2e7d02bea3f548f21e8ec1ef074"

# Virtuální klávesy používané v .klc.
VK = {"SPACE": 0x20, "DECIMAL": 0x6E, "OEM_1": 0xBA, "OEM_PLUS": 0xBB, "OEM_COMMA": 0xBC,
      "OEM_MINUS": 0xBD, "OEM_PERIOD": 0xBE, "OEM_2": 0xBF, "OEM_3": 0xC0, "OEM_4": 0xDB,
      "OEM_5": 0xDC, "OEM_6": 0xDD, "OEM_7": 0xDE, "OEM_8": 0xDF, "OEM_102": 0xE2}


def vk_code(name):
    if len(name) == 1 and name.isalnum():
        return ord(name.upper())
    return VK[name]


def klc_char(token):
    """Znak ze sloupce .klc (jeden znak, nebo hex kód; -1 = nic)."""
    if token == "-1":
        return None
    if token.endswith("@"):
        raise ValueError("mrtvé klávesy verze pro 9x nepodporuje")
    return token if len(token) == 1 else chr(int(token, 16))


# --- 1. Odvození .klc pro Windows 9x ------------------------------------------------

def derive_klc(text):
    """Vrátí (upravený text .klc, seznam kláves) pro Windows 9x."""
    out, rows = [], []
    section = None
    for raw in text.split("\r\n"):
        code, sep, comment = raw.partition("//")
        fields = code.split()
        if fields and fields[0].isupper() and fields[0].isalpha():
            section = fields[0]
        if section == "LOCALEID" and fields and fields[0] == "LOCALEID":
            raw = f'LOCALEID\t"{LOCALE_ID}"'
        elif section == "LAYOUT" and fields and fields[0] != "LAYOUT":
            if fields[0] == "-1":  # pokračovací řádek SGCap: znaky při zapnutém Caps Locku
                sg = fields[3:]
                if len(sg) == 1:   # doplníme Caps+Shift = znak ze Shiftu (číslice)
                    sg.append(rows[-1]["tokens"][1])
                rows[-1]["sgcap"] = [klc_char(t) for t in sg]
                fields = fields[:3] + sg
            else:
                tokens = fields[3:]
                for i, t in enumerate(tokens):
                    ch = klc_char(t)
                    if ch is not None and ord(ch) in OMITTED:
                        tokens[i] = "-1"
                fields = fields[:3] + tokens
                rows.append({"sc": int(fields[0], 16), "vk": vk_code(fields[1]), "cap": fields[2],
                             "tokens": tokens, "chars": [klc_char(t) for t in tokens], "sgcap": None})
            raw = "\t".join(fields) + ("\t" + sep + comment if sep else "")
        out.append(raw)
    return "\r\n".join(out), rows


def codepage_table():
    """Tabulka kódové stránky ve formátu unicode.org (pro klc2kbd --cp)."""
    lines = []
    for b in range(256):
        try:
            lines.append(f"0x{b:02X}\t0x{ord(bytes([b]).decode(CODEPAGE)):04X}")
        except UnicodeDecodeError:
            lines.append(f"0x{b:02X}")  # nedefinovaný kód
    return "\n".join(lines) + "\n"


# --- 2. Sestavení klc2kbd a převod ------------------------------------------------------

def build_klc2kbd(workdir):
    src = os.path.join(workdir, "klc2kbd")
    run = lambda *cmd: subprocess.run(cmd, cwd=src, check=True, stdout=subprocess.DEVNULL)
    os.makedirs(src)
    run("git", "init", "-q")
    run("git", "fetch", "-q", "--depth", "1", KLC2KBD_REPO, KLC2KBD_COMMIT)
    run("git", "checkout", "-q", "FETCH_HEAD")
    cxx = os.environ.get("CXX") or shutil.which("c++") or shutil.which("g++") or shutil.which("clang++")
    if not cxx:
        sys.exit("CHYBA: nenalezen kompilátor C++ (nastavte proměnnou CXX)")
    sources = sorted(f for f in os.listdir(src) if f.endswith(".cpp"))
    run(cxx, "-std=c++11", "-O2", "-o", "klc2kbd", *sources)
    return os.path.join(src, "klc2kbd")


def convert(klc2kbd, klc_text, workdir):
    klc_path = os.path.join(workdir, "csen9x.klc")
    cp_path = os.path.join(workdir, "cp1250.txt")
    kbd_path = os.path.join(workdir, KBD_FILE)
    with open(klc_path, "wb") as f:
        f.write(b"\xff\xfe" + klc_text.encode("utf-16-le"))
    with open(cp_path, "w", encoding="ascii") as f:
        f.write(codepage_table())
    res = subprocess.run([klc2kbd, "--cp", cp_path, "-o", kbd_path, klc_path],
                         capture_output=True, text=True)
    if res.returncode != 0 or "SUCCESS" not in res.stdout:
        sys.exit("CHYBA: klc2kbd selhal:\n" + res.stdout + res.stderr)
    with open(kbd_path, "rb") as f:
        return f.read()


# --- 3. Kontrola výsledného KBD ----------------------------------------------------------

# Pořadí 16 tabulek ToAsc v KBD (podle klc2kbd): stav modifikátorů -> zdroj znaků.
TABLES = ["norm", "norm", "shift", "shift", "ctrl", "ctrl_shift", "altgr", "altgr_shift",
          "caps", "caps", "caps_shift", "caps_shift", "ctrl", "ctrl_shift", "caps_altgr", "caps_altgr_shift"]


def expected_chars(row):
    """Znaky klávesy pro jednotlivé stavy, jak je definuje .klc (sémantika MSKLC)."""
    c0, c1, c2, c6, c7 = (row["chars"] + [None] * 5)[:5]
    cap = row["cap"]
    bits = 0 if cap == "SGCap" else int(cap, 16)
    exp = {"norm": c0, "shift": c1, "ctrl": c2, "ctrl_shift": None, "altgr": c6, "altgr_shift": c7}
    if cap == "SGCap":
        exp["caps"], exp["caps_shift"] = row["sgcap"][0], row["sgcap"][1]
    else:
        exp["caps"], exp["caps_shift"] = (c1, c0) if bits & 1 else (c0, c1)
    exp["caps_altgr"], exp["caps_altgr_shift"] = (c7, c6) if bits & 4 else (c6, c7)
    return exp


def check_kbd(data, rows):
    """Rozdekóduje KBD a porovná jeho tabulky s .klc. Vrátí počet kontrol."""
    errors, checks = [], 0

    def expect(what, got, want):
        nonlocal checks
        checks += 1
        if got != want:
            errors.append(f"{what}: v KBD {got!r}, očekáváno {want!r}")

    expect("signatura", data[:2], b"DS")
    expect("LOCALEID", struct.unpack_from("<I", data, 2)[0], int(LOCALE_ID, 16))
    hdr = 0x1C
    w = struct.unpack_from("<19H", data, hdr)
    flags, _nstate, ntables, ndead, nlig = w[:5]
    off_tables, off_vkeys, off_lens = w[7], w[8], w[9]
    off_scan, off_vk, nkeys, off_ansi = w[11], w[12], w[13], w[14]
    expect("velikost dat", struct.unpack_from("<H", data, 12)[0], len(data) - hdr)
    expect("příznak AltGr", bool(flags & 0x08), True)
    expect("počet tabulek", ntables + 1, len(TABLES))
    expect("mrtvé klávesy", ndead, 0)
    expect("ligatury", nlig, 0)

    expect("počet kláves", nkeys, len(rows))
    expect("scancody", list(data[hdr + off_scan:hdr + off_scan + nkeys]), [r["sc"] for r in rows])
    expect("virtuální klávesy", list(data[hdr + off_vk:hdr + off_vk + nkeys]), [r["vk"] for r in rows])

    expected = [expected_chars(r) for r in rows]
    for i, state in enumerate(TABLES):
        asc = struct.unpack_from("<H", data, hdr + off_tables + 2 * i)[0]
        vks = struct.unpack_from("<H", data, hdr + off_vkeys + 2 * i)[0]
        n = data[hdr + off_lens + i]
        got = dict(zip(data[hdr + vks:hdr + vks + n], data[hdr + asc:hdr + asc + n]))
        for row, exp in zip(rows, expected):
            ch = exp[state]
            want = ch.encode(CODEPAGE)[0] if ch is not None else None
            expect(f"tabulka {i} ({state}) VK 0x{row['vk']:02X}", got.get(row["vk"]), want)
        expect(f"tabulka {i} ({state}) navíc", sorted(set(got) - {r["vk"] for r in rows}), [])

    for e in errors:
        print("CHYBA " + e)
    if errors:
        sys.exit(f"KBD neodpovídá zdroji: {len(errors)} chyb z {checks} kontrol")
    return checks


# --- 4. Registrace a instalační dávka -----------------------------------------------------

def reg_text():
    return "\r\n".join([
        "REGEDIT4",
        "",
        f"[HKEY_LOCAL_MACHINE\\System\\CurrentControlSet\\Control\\Keyboard Layouts\\{LOCALE_ID}]",
        f'"layout file"="{KBD_FILE}"',
        f'"layout text"="{LAYOUT_TEXT}"',
        f'"layout id"="{LAYOUT_ID}"',
        "", "",
    ]).encode(CODEPAGE)


def bat_text():
    return "\r\n".join([
        "@ECHO OFF",
        "REM Instalace rozlozeni Czenglish pro Windows 95/98/Me.",
        f"REM Spustte poklepanim ze slozky, ve ktere je {KBD_FILE} a {REG_FILE}.",
        f"IF NOT EXIST {KBD_FILE} GOTO CHYBA",
        f"IF NOT EXIST {REG_FILE} GOTO CHYBA",
        f"COPY {KBD_FILE} %windir%\\SYSTEM\\{KBD_FILE}",
        f"REGEDIT {REG_FILE}",
        "ECHO.",
        "ECHO Hotovo. Restartujte Windows a v Ovladacich panelech > Klavesnice > Jazyk",
        "ECHO pridejte rozlozeni Cesko-anglicka (QWERTZ).",
        "GOTO KONEC",
        ":CHYBA",
        f"ECHO Chyba: v aktualni slozce chybi {KBD_FILE} nebo {REG_FILE}.",
        ":KONEC",
        "PAUSE",
        "",
    ]).encode("ascii")


# --- main -----------------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Sestaví verzi rozložení pro Windows 95/98/Me.")
    parser.add_argument("--check", action="store_true", help="jen ověří uložené soubory")
    parser.add_argument("--klc2kbd", help="cesta k už sestavenému klc2kbd")
    args = parser.parse_args()

    with open(SOURCE_KLC, encoding="utf-16") as f:
        klc_text, rows = derive_klc(f.read().replace("\r\n", "\n").replace("\n", "\r\n"))

    outputs = {REG_FILE: reg_text(), BAT_FILE: bat_text()}
    if args.check:
        with open(os.path.join(HERE, KBD_FILE), "rb") as f:
            kbd = f.read()
        for name, content in outputs.items():
            with open(os.path.join(HERE, name), "rb") as f:
                if f.read() != content:
                    sys.exit(f"CHYBA: {name} neodpovídá tomu, co generuje build.py")
    else:
        with tempfile.TemporaryDirectory() as workdir:
            klc2kbd = args.klc2kbd or build_klc2kbd(workdir)
            kbd = convert(klc2kbd, klc_text, workdir)
        outputs[KBD_FILE] = kbd

    checks = check_kbd(kbd, rows)
    if not args.check:
        for name, content in outputs.items():
            with open(os.path.join(HERE, name), "wb") as f:
                f.write(content)
    print(f"OK: {KBD_FILE} odpovídá Win/csen.klc ({checks} kontrol), "
          f"{'ověřeno' if args.check else 'zapsáno'}: {', '.join(sorted(set(outputs) | {KBD_FILE}))}")


if __name__ == "__main__":
    main()
