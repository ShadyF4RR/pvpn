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

Pure Python 3 standard library — no Proton software.

## Install (so you can just type `pvpn ...`)

```powershell
install.bat                 # Windows: pip-installs the pvpn command for your user
```
```bash
./install.sh                # Linux/macOS (or: pipx install .  /  pip install --user .)
```
No-install usage also works: `python pvpn.py <command>` / `pvpn.bat <command>`.

## Guest mode (no account, recommended for the free tier)

```powershell
pvpn guest login                 # enroll a credentialless guest session (once)
pvpn guest servers               # live list of free servers with load/score
pvpn guest servers --country NL  # filter by country
pvpn guest connect               # best free server right now, via WireGuard
pvpn guest connect NL            # best server in the Netherlands
pvpn guest connect --country US --random
pvpn guest status                # tunnel up? current public IP
pvpn guest disconnect
pvpn guest logout                # delete the stored guest session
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
pvpn set-credentials            # paste OpenVPN username/password once
pvpn import C:\path\to\free-ovpn-folder
```

Credentials can also come from the environment instead of being stored:
`PROTON_OPENVPN_USER` and `PROTON_OPENVPN_PASS`.

## Usage (account mode)

```powershell
pvpn servers                  # list all free servers (name, country, host, protocol)
pvpn servers --country NL     # filter by country
pvpn connect NL               # connect to a free server in the Netherlands
pvpn connect --country US     # or pick by country
pvpn connect us-free-12       # by server name
pvpn connect --random         # random free server
pvpn connect --dry-run NL     # prepare config, print the openvpn command, don't connect
pvpn status                   # am I connected? current public IP
pvpn disconnect               # stop the connection
pvpn whereami                 # current public IP
```

On Windows run from an **Administrator** terminal (OpenVPN needs to add
routes). On Linux/macOS prefix with `sudo`.

WireGuard instead of OpenVPN: download a WireGuard config from
account.protonvpn.com and run `pvpn wg path\to\config.conf`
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
