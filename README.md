<img src="assets/icon.svg" width="64" height="64" alt="">

# pvpn

**Connect to Proton VPN's free servers from the command line — no Proton account, no Proton app.**

`pvpn` is a standalone Python CLI (standard library only) that uses the same
credentialless "Continue as guest" flow as the official ProtonVPN Android app:
it enrolls an anonymous guest session with Proton's API, picks the best free
server for you, and connects over WireGuard. You choose the country — no random
roulette, no signup, no email.

```
pvpn servers                 # live free-server list with load/score
pvpn connect                 # best free server right now
pvpn connect NL              # best free server in the Netherlands
pvpn connect --country US    # by country
pvpn status                  # am I connected? current public IP
pvpn disconnect
```

## Install

### Download a standalone binary (no Python needed) — self-installing

Grab the latest release from **[Releases](https://github.com/ShadyF4RR/pvpn/releases)** and run it once:

| File | Platform |
|---|---|
| `pvpn-windows-x86_64.exe` | Windows x64 — run it once, it installs `pvpn` to your user PATH |
| `pvpn-windows-arm64.exe` | Windows ARM64 — same |
| `pvpn-linux-x86_64` | Linux — `chmod +x pvpn-linux-x86_64 && ./pvpn-linux-x86_64 install` |
| `pvpn-macos-arm64` | macOS Apple Silicon — `chmod +x pvpn-macos-arm64 && ./pvpn-macos-arm64 install` |

```powershell
.\pvpn-windows-x86_64.exe          # run once -> installs to %LOCALAPPDATA%\pvpn and adds it to your PATH
# open a NEW terminal, then:
pvpn servers                       # works from any normal (non-admin) cmd
pvpn connect NL                    # asks for Administrator via UAC prompt automatically - just accept
```

`pvpn install` / `pvpn uninstall` manage the PATH entry explicitly. Any OS with Python 3.8+ can instead `pip install pvpn-1.0.2-py3-none-any.whl`.

### Or install from source

Requires **Python 3.8+** and a **WireGuard** client (not the Proton app):

```powershell
# Windows
install.bat                 # installs the pvpn command + enrolls a guest session
# or: pip install --user .   /   pipx install .
```
```bash
# Linux / macOS
./install.sh                # or: pipx install .   /   pip install --user .
```

WireGuard client binary:
- Windows: https://www.wireguard.com/install (`wireguard.exe`), run `pvpn` from an **Administrator** terminal
- Linux: `sudo apt install wireguard-tools` (provides `wg-quick`)
- macOS: `brew install wireguard-tools`

No-install usage also works from a checkout: `python pvpn.py <command>` or `pvpn.bat <command>`.

The installer enrolls a guest session automatically; if it skips, `pvpn connect`
enrolls lazily on first use. Sessions are cached in `~/.pvpn/guest.json` and
re-enrolled automatically when they expire.

## Commands

| Command | What it does |
|---|---|
| `pvpn servers [query] [--country NL] [--json] [--limit N]` | Live free-tier servers, best first (load + score) |
| `pvpn connect [SERVER] [--country XX] [--random] [--dry-run]` | Connect via WireGuard to the best free server (guest mode, default) |
| `pvpn connect ... --account` | OpenVPN mode with a free Proton account (see below) |
| `pvpn status` | Connection state + current public IP |
| `pvpn disconnect` | Stop the tunnel |
| `pvpn whereami` | Current public IP |
| `pvpn guest login / logout` | Manage the stored guest session explicitly |
| `pvpn setup` | Print setup instructions |
| `pvpn --version` | Version |

`pvpn connect --dry-run NL` writes the WireGuard config to `~/.pvpn/run/` and
prints it without connecting — handy for checking what would be used.

## Account mode (optional)

If you have a free Proton account and prefer OpenVPN with your own configs:

```powershell
pvpn set-credentials          # paste the OpenVPN username/password from the website once
pvpn import C:\path\to\free-ovpn-folder   # .ovpn files from account.protonvpn.com
pvpn servers --account        # list imported free servers
pvpn connect NL --account     # connect via system openvpn
```

Credentials can also come from `PROTON_OPENVPN_USER` / `PROTON_OPENVPN_PASS`.
OpenVPN binary: `winget install --id OpenVPNTechnologies.OpenVPN` (Windows),
`sudo apt install openvpn` (Linux), `brew install openvpn` (macOS).

## How it works

1. `POST /auth/v4/sessions` with an Android device-challenge payload → anonymous token
2. `POST /auth/v4/credentialless` → guest token with the `vpn` scope (the Android app's "Continue as guest")
3. `GET /vpn/v1/logicals` → free (Tier 0) servers with live load/score, WireGuard public keys and entry IPs
4. `POST /vpn/v1/certificate` → WireGuard session certificate for a locally generated Ed25519 key (pure-Python, RFC 8032); its X25519 form is the tunnel private key
5. A wg-quick config with Proton's fixed tunnel addresses (`10.2.0.2/32`, DNS `10.2.0.1`) is written and brought up via `wg-quick` / `wireguard.exe`

## Troubleshooting

- **`pvpn connect` says no WireGuard client** → install WireGuard (links above); on Windows use an Administrator terminal.
- **Windows elevation** → on Windows, `pvpn connect` / `pvpn disconnect` automatically relaunch themselves with a UAC "Administrator" prompt when run from a normal terminal; just accept it. If the prompt is declined, run pvpn from an Administrator terminal instead.
- **Server name with `#` (e.g. `NL-FREE#90`)** → quote it in PowerShell/cmd: `pvpn connect "NL-FREE#90"`, otherwise `#...` is treated as a comment and the name is truncated.
- **Server list empty / API errors** → Proton rotates accepted app versions; bump `APP_VERSION` in [pvpn/guest.py](pvpn/guest.py). `pvpn guest logout` then retry to force re-enrollment.
- **Windows: "not recognized" after install** → open a new terminal (PATH refresh), or run `%APPDATA%\Python\PythonXY\Scripts\pvpn.exe`.

## Files

- [pvpn.py](pvpn.py) — no-install launcher
- [pvpn/cli.py](pvpn/cli.py) — commands
- [pvpn/guest.py](pvpn/guest.py) — guest session, server list, certificate, Ed25519/X25519, wg config
- [pvpn/ovpn.py](pvpn/ovpn.py) — `.ovpn` parsing (account mode)
- [pvpn/runner.py](pvpn/runner.py) — locating/launching openvpn and wireguard
- [pvpn/store.py](pvpn/store.py) — state under `~/.pvpn/`
- [pyproject.toml](pyproject.toml) — packaging (`pvpn` console script)
- [install.bat](install.bat) / [install.sh](install.sh) — one-step installers

## License

MIT — see [LICENSE](LICENSE). Not affiliated with Proton AG; uses the same
public API flow as their open-source Android app.
