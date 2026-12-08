#!/usr/bin/env python3
"""Añade los accesos de la TV box a shortcuts.vdf de Steam (formato VDF binario).

Uso: tvbox-shortcuts.py <ruta a userdata/<id>/config/shortcuts.vdf>
Steam debe estar cerrado: si está abierto, sobrescribe el archivo al salir.
No duplica: si ya existe un acceso con el mismo nombre, lo deja como está.
"""
import struct
import sys
import zlib
from pathlib import Path

FLATPAK = "/usr/bin/flatpak"
CHROME = ("run --branch=stable --arch=x86_64 --command=/app/bin/chrome com.google.Chrome "
          "--start-fullscreen --kiosk --no-first-run --no-default-browser-check")
EDGE = ("run --arch=x86_64 com.microsoft.Edge "
        "--start-fullscreen --kiosk --no-first-run --no-default-browser-check")
TV_UA = ("--user-agent=\"Mozilla/5.0 (SMART-TV; Linux; Tizen 6.0) AppleWebKit/538.1 "
         "(KHTML, like Gecko) Version/6.0 TV Safari/538.1\"")

ACCESOS = [
    ("YouTube", f"{CHROME} {TV_UA} https://www.youtube.com/tv", "com.google.Chrome"),
    ("Netflix", f"{CHROME} https://www.netflix.com", "com.google.Chrome"),
    ("Disney+", f"{CHROME} https://www.disneyplus.com", "com.google.Chrome"),
    ("Prime Video", f"{CHROME} https://www.primevideo.com", "com.google.Chrome"),
    ("Max", f"{CHROME} https://play.max.com", "com.google.Chrome"),
    ("Paramount+", f"{CHROME} https://www.paramountplus.com", "com.google.Chrome"),
    ("Xbox Cloud Gaming", f"{EDGE} https://www.xbox.com/play", "com.microsoft.Edge"),
    ("GeForce NOW", f"{CHROME} https://play.geforcenow.com", "com.google.Chrome"),
    ("PS5 Remote Play (chiaki-ng)", "run io.github.streetpea.Chiaki4deck", "io.github.streetpea.Chiaki4deck"),
    ("Kodi", "run tv.kodi.Kodi", "tv.kodi.Kodi"),
    ("Emuladores (RetroDECK)", "run net.retrodeck.retrodeck", "net.retrodeck.retrodeck"),
]


# --- VDF binario: 0x00 = mapa, 0x01 = texto, 0x02 = entero 32 bits, 0x08 = fin de mapa ---
def _cstr(data, i):
    end = data.index(b"\x00", i)
    return data[i:end].decode("utf-8", "replace"), end + 1


def _parse_map(data, i):
    out = {}
    while True:
        t = data[i]
        i += 1
        if t == 0x08:
            return out, i
        key, i = _cstr(data, i)
        if t == 0x00:
            out[key], i = _parse_map(data, i)
        elif t == 0x01:
            out[key], i = _cstr(data, i)
        elif t == 0x02:
            out[key] = struct.unpack_from("<i", data, i)[0]
            i += 4
        else:
            raise ValueError(f"tipo VDF desconocido {t:#x} en {i}")


def _dump_map(m):
    b = bytearray()
    for k, v in m.items():
        kb = k.encode() + b"\x00"
        if isinstance(v, dict):
            b += b"\x00" + kb + _dump_map(v)
        elif isinstance(v, int):
            b += b"\x02" + kb + struct.pack("<i", v)
        else:
            b += b"\x01" + kb + str(v).encode() + b"\x00"
    return bytes(b + b"\x08")


def leer(path):
    if not path.exists() or path.stat().st_size == 0:
        return {}
    data = path.read_bytes()
    if data[0] != 0x00:
        raise ValueError("shortcuts.vdf no tiene el formato esperado")
    key, i = _cstr(data, 1)
    m, _ = _parse_map(data, i)
    return m


def escribir(path, shortcuts):
    data = b"\x00shortcuts\x00" + _dump_map(shortcuts) + b"\x08"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def appid(exe, nombre):
    uid = zlib.crc32((exe + nombre).encode()) | 0x80000000
    return struct.unpack("<i", struct.pack("<I", uid))[0]


def main():
    path = Path(sys.argv[1])
    shortcuts = leer(path)
    existentes = {v.get("AppName", v.get("appname")) for v in shortcuts.values() if isinstance(v, dict)}
    n = max((int(k) for k in shortcuts if k.isdigit()), default=-1) + 1
    exe = f'"{FLATPAK}"'
    for nombre, opciones, app in ACCESOS:
        if nombre in existentes:
            continue
        shortcuts[str(n)] = {
            "appid": appid(exe, nombre),
            "AppName": nombre,
            "Exe": exe,
            "StartDir": '"/usr/bin/"',
            "icon": f"/var/lib/flatpak/exports/share/icons/hicolor/256x256/apps/{app}.png",
            "ShortcutPath": "",
            "LaunchOptions": opciones,
            "IsHidden": 0,
            "AllowDesktopConfig": 1,
            "AllowOverlay": 1,
            "OpenVR": 0,
            "Devkit": 0,
            "DevkitGameID": "",
            "DevkitOverrideAppID": 0,
            "LastPlayTime": 0,
            "FlatpakAppID": "",
            "tags": {"0": "TV"},
        }
        print(f"añadido: {nombre}")
        n += 1
    escribir(path, shortcuts)


if __name__ == "__main__":
    main()
