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


def wg_state_file():
    return os.path.join(store.run_dir(), "wg.state")


def _save_wg_state(state):
    store.ensure_dirs()
    import json

    with open(wg_state_file(), "w", encoding="utf-8") as fh:
        json.dump(state, fh)


def _load_wg_state():
    import json

    try:
        with open(wg_state_file(), "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def wg_up(conf_path):
    """Bring up a WireGuard tunnel. Returns a state dict for wg_down/status."""
    kind, binary = find_wg_quick()
    if not binary:
        raise FileNotFoundError(
            "neither wg-quick nor wireguard.exe found.\n"
            + ("Windows: install WireGuard from https://www.wireguard.com/install "
               "(the WireGuard app, NOT the Proton app)."
               if os.name == "nt" else "Install wireguard-tools (wg-quick).")
        )
    name = os.path.splitext(os.path.basename(conf_path))[0]
    if kind == "wireguard":  # Windows: install the tunnel as a service
        subprocess.run([binary, "/installtunnelservice", conf_path], check=True)
        state = {"mode": "service", "name": name, "conf": conf_path, "binary": binary}
    else:
        cmd = ["wg-quick", "up", conf_path]
        if os.geteuid() != 0:
            cmd = ["sudo"] + cmd
        subprocess.run(cmd, check=True)
        state = {"mode": "wg-quick", "name": name, "conf": conf_path, "binary": binary}
    _save_wg_state(state)
    return state


def wg_down():
    state = _load_wg_state()
    if not state:
        return False
    if state["mode"] == "service":
        subprocess.run([state["binary"], "/uninstalltunnelservice", state["name"]], check=False)
    else:
        cmd = ["wg-quick", "down", state["conf"]]
        if os.geteuid() != 0:
            cmd = ["sudo"] + cmd
        subprocess.run(cmd, check=False)
    try:
        os.remove(wg_state_file())
    except OSError:
        pass
    return True


def wg_status():
    return _load_wg_state()
