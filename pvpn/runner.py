"""Locating and launching the system OpenVPN / WireGuard clients."""

import os
import shutil
import subprocess

from . import store

_WINDOWS_OPENVPN_PATHS = [
    r"C:\Program Files\OpenVPN\bin\openvpn.exe",
    r"C:\Program Files (x86)\OpenVPN\bin\openvpn.exe",
    os.path.expandvars(r"%ProgramFiles%\OpenVPN\bin\openvpn.exe"),
    os.path.expandvars(r"%ProgramFiles(x86)%\OpenVPN\bin\openvpn.exe"),
]

_WINDOWS_WG_PATHS = [
    r"C:\Program Files\WireGuard\wireguard.exe",
    os.path.expandvars(r"%ProgramFiles%\WireGuard\wireguard.exe"),
]


def find_binary(name, extra_paths=()):
    found = shutil.which(name)
    if found:
        return found
    for p in extra_paths:
        if p and os.path.isfile(p):
            return p
    return None


def find_openvpn():
    return find_binary("openvpn", _WINDOWS_OPENVPN_PATHS if os.name == "nt" else ())


def find_wg_quick():
    if os.name == "nt":
        wg = find_binary("wireguard", _WINDOWS_WG_PATHS)
        return ("wireguard", wg) if wg else (None, None)
    p = find_binary("wg-quick")
    return ("wg-quick", p) if p else (None, None)


def launch_openvpn(config_path, auth_path):
    """Start openvpn in the foreground of this terminal; returns the Popen."""
    binary = find_openvpn()
    if not binary:
        raise FileNotFoundError(
            "openvpn binary not found.\n" + store.platform_hint()
        )
    store.ensure_dirs()
    log = open(store.log_file(), "ab", buffering=0)
    proc = subprocess.Popen(
        [binary, "--config", config_path, "--auth-user-pass", auth_path],
        stdout=log,
        stderr=subprocess.STDOUT,
    )
    store.write_pid(proc.pid)
    return proc


def launch_wireguard(conf_path):
    kind, binary = find_wg_quick()
    if not binary:
        raise FileNotFoundError(
            "neither wg-quick nor wireguard.exe found.\n"
            + ("Windows: install WireGuard from wireguard.com (no Proton app needed)."
               if os.name == "nt" else "Install wireguard-tools.")
        )
    if kind == "wireguard":  # Windows: install tunnel as a service
        subprocess.run([binary, "/installtunnelservice", conf_path], check=True)
        return None
    proc = subprocess.Popen(["sudo", "wg-quick", "up", conf_path])
    return proc
