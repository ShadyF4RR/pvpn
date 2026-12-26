<img src="assets/icon.svg" width="64" height="64" alt="">

# pvpn — Proton VPN free servers from the command line

A standalone Python CLI that connects you to **Proton VPN free-tier servers**
without installing the Proton VPN app. Two modes:

- **`pvpn guest ...` — no account at all.** Uses the same credentialless
  "Continue as guest" flow as the official ProtonVPN Android app
  (`POST /auth/v4/sessions` → `/auth/v4/credentialless` → free server list →
  WireGuard certificate), so you can use the free tier with zero signup.
- **`pvpn connect ...` — with a free Proton account**, using `.ovpn` configs
  downloaded once from the website and the system OpenVPN client.

Pure Python 3 standard library — no pip installs, no Proton software.

## Guest mode (no account, recommended for the free tier)

```powershell
python pvpn.py guest login                 # enroll a credentialless guest session (once)
python pvpn.py guest servers               # live list of free servers with load/score
python pvpn.py guest servers --country NL  # filter by country
python pvpn.py guest connect               # best free server right now, via WireGuard
python pvpn.py guest connect NL            # best server in the Netherlands
python pvpn.py guest connect --country US --random
python pvpn.py guest status                # tunnel up? current public IP
python pvpn.py guest disconnect
python pvpn.py guest logout                # delete the stored guest session
```

Guest mode needs a **WireGuard** client binary (not the Proton app):
- Windows: install WireGuard from https://www.wireguard.com/install
  (pvpn drives `wireguard.exe /installtunnelservice`), run from an Administrator terminal.
- Linux/macOS: `wireguard-tools` (`wg-quick`).

The guest session is cached in `~/.pvpn/guest.json` and refreshed/re-enrolled
automatically when it expires. `guest connect --dry-run` writes the WireGuard
config to `~/.pvpn/run/` and prints it without connecting.

## Account mode (one-time setup, no Proton app needed)

```powershell
python pvpn.py setup        # prints these instructions
```

1. Create a free Proton account at https://account.protonvpn.com/signup (browser).
2. On the website: **Account → OpenVPN / IKEv2 username** — copy that username
   and password (different from your login password).
3. On the website: **Downloads → OpenVPN configuration files** — choose UDP
   and download the **free server configurations** (a folder of `.ovpn` files).
4. Store credentials and configs once:

```powershell
python pvpn.py set-credentials        # paste OpenVPN username/password once
python pvpn.py import C:\path\to\free-ovpn-folder
```

Credentials can also come from the environment instead of being stored:
`PROTON_OPENVPN_USER` and `PROTON_OPENVPN_PASS`.

## Usage

```powershell
python pvpn.py servers                  # list all free servers (name, country, host, protocol)
python pvpn.py servers --country NL     # filter by country
python pvpn.py connect NL              # connect to a free server in the Netherlands
python pvpn.py connect --country US     # by country
python pvpn.py connect us-free-12      # by server name
python pvpn.py connect --random        # random free server
python pvpn.py connect --dry-run NL    # prepare config, print the openvpn command, don't connect
python pvpn.py status                   # am I connected? current public IP
python pvpn.py disconnect             # stop the connection
python pvpn.py whereami                 # current public IP
```

On Windows use `pvpn.bat servers` etc., and run from an **Administrator**
terminal (OpenVPN needs to add routes). On Linux/macOS prefix with `sudo`.

WireGuard instead of OpenVPN: download a WireGuard config from
account.protonvpn.com and run `python pvpn.py wg path\to\config.conf`
(uses `wg-quick`, or `wireguard.exe` on Windows).

## Prerequisites

- Python 3.8+
- Guest mode: the **WireGuard** client (`wireguard.exe` on Windows,
  `wg-quick` elsewhere) — no Proton software, no account.
- Account mode: the **OpenVPN** client binary (not the Proton app):
  - Windows: `winget install --id OpenVPNTechnologies.OpenVPN`
  - Linux: `sudo apt install openvpn`
  - macOS: `brew install openvpn`
- Account mode needs a free Proton account and the OpenVPN username/password
  shown once on the website; the tool never performs an interactive login.

## How it works

- `pvpn import` copies the `.ovpn` files you downloaded from the Proton
  website into `~/.pvpn/configs/`.
- `pvpn servers` parses those files and lists the free-tier entries
  (Proton names free configs `xx-free-*.protonvpn.*.ovpn`).
- `pvpn connect` picks a server (by country/name, lowest load when live data is
  available, or random), writes a ready-to-run config with your credentials
  injected into `~/.pvpn/run/`, and launches `openvpn --config ...`.
- `--live` optionally queries `api.protonvpn.ch/vpn/logicals` for current
  server loads; that endpoint requires an API token, so by default pvpn works
  fully offline from your imported configs.

## Files

- [pvpn.py](pvpn.py) — launcher (`python pvpn.py <command>`)
- [pvpn/cli.py](pvpn/cli.py) — commands
- [pvpn/guest.py](pvpn/guest.py) — credentialless guest flow, pure-python Ed25519/X25519, wg config builder
- [pvpn/ovpn.py](pvpn/ovpn.py) — `.ovpn` parsing and server selection
- [pvpn/proton_api.py](pvpn/proton_api.py) — optional live API access
- [pvpn/runner.py](pvpn/runner.py) — locating/launching openvpn and wireguard
- [pvpn/store.py](pvpn/store.py) — credentials and state under `~/.pvpn/`
