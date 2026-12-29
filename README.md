<img src="assets/icon.svg" width="64" height="64" alt="">

# pvpn

A fast, lightweight **Proton VPN client for Windows, macOS and Linux** — straight from the terminal. **No Proton account, no Proton app, no signup.** It uses the same credentialless "guest" flow as the official Android app, picks the best free server for you, and connects over WireGuard.

Unlike the official Proton VPN apps, pvpn:

- **Needs no account at all** — free tier, zero credentials (guest mode, like the Android app's "Continue as guest")
- **Needs no Proton software** — just the free WireGuard client, or the standalone exe which needs nothing else
- **Picks the best server for you** — live load/score from Proton's API, or choose a country yourself
- **Installs itself to your PATH** — download the exe, run it once, then `pvpn` works in any terminal
- **Elevates itself** — on Windows, `pvpn connect` shows the UAC prompt automatically; no admin terminal needed
- **Pure Python standard library** (or a single standalone binary) — no Electron, no bloat

## Quick start

```powershell
# Windows — download pvpn-windows-arm64.exe (or -x86_64.exe) from Releases and run it once:
.\pvpn-windows-arm64.exe        # self-installs to your user PATH
# open a NEW terminal:
pvpn servers
pvpn connect                     # UAC prompt -> Yes -> connected
pvpn connect NL                # Netherlands
```

```bash
# Linux / macOS — download the binary from Releases:
chmod +x pvpn-linux-x86_64 && ./pvpn-linux-x86_64    # self-installs to ~/.local/bin
# new shell:
pvpn servers
sudo pvpn connect NL            # WireGuard needs root; pvpn wraps wg-quick with sudo
```

```console
$ pvpn servers --country NL | head -6
NAME             CC  LOAD   SCORE   IP               CITY
----------------------------------------------------------------------
NL-FREE#162      NL     77%  3.98    185.107.56.130   Amsterdam
NL-FREE#209      NL     74%  4.99    185.184.195.132  Amsterdam
NL-FREE#137      NL     76%  4.99    169.150.218.75   Amsterdam

$ pvpn connect NL
selected NL-FREE#162 (NL) load=77% score=3.98 endpoint=185.107.56.130:51820
tunnel 'guest-nl' is up (service). Disconnect with: pvpn disconnect

$ pvpn status
connected (wireguard tunnel 'guest-nl')
public IP: 185.107.56.130
```

## Install

### Standalone binary (recommended — no Python needed)

Grab the latest asset from **[Releases](https://github.com/ShadyF4RR/pvpn/releases)** and run it once; it installs itself to your user PATH:

| File | Platform |
|---|---|
| `pvpn-windows-x86_64.exe` | Windows x64 |
| `pvpn-windows-arm64.exe` | Windows ARM64 (Snapdragon X) |
| `pvpn-linux-x86_64` | Linux x86_64 |
| `pvpn-macos-arm64` | macOS Apple Silicon |

```powershell
.\pvpn-windows-x86_64.exe install     # or just run it with no arguments
pvpn uninstall                        # removes it again
```

### pip / pipx (any OS with Python 3.8+)

```bash
pipx install pvpn          # or: pip install --user pvpn   /   pip install pvpn-1.0.3-py3-none-any.whl
```

### From source

```bash
git clone https://github.com/ShadyF4RR/pvpn.git && cd pvpn
./install.sh                 # or: install.bat on Windows, or: pip install .
pvpn --version
```

### Requirements

- **WireGuard client** (the WireGuard app, *not* the Proton app): https://www.wireguard.com/install (Windows), `wireguard-tools` (`wg-quick`) on Linux/macOS
- Windows: `pvpn connect` auto-shows the UAC Administrator prompt — just accept it
- Linux/macOS: run `pvpn connect` with `sudo` (or accept that wg-quick needs root)

## Usage

```console
$ pvpn servers [query] [--country NL] [--json]   # live free servers, best first
$ pvpn connect [SERVER] [--country NL] [--random] [--dry-run]
$ pvpn status                                     # tunnel state + current public IP
$ pvpn disconnect
$ pvpn whereami                                   # current public IP
$ pvpn install / uninstall                        # manage the PATH install
$ pvpn guest login / logout                       # manage the stored guest session
$ pvpn setup                                      # print setup help
```

Notes:

- Quote server names containing `#` in PowerShell/cmd: `pvpn connect "NL-FREE#90"` (`#` starts a comment otherwise)
- `pvpn connect --dry-run NL` writes the WireGuard config to `~/.pvpn/run/` and prints it without connecting
- Guest sessions are cached in `~/.pvpn/guest.json` and re-enrolled automatically when they expire

### Account mode (optional, OpenVPN)

If you have a free Proton account and prefer OpenVPN with your own configs:

```powershell
pvpn set-credentials          # paste the OpenVPN username/password from account.protonvpn.com once
pvpn import C:\path\to\free-ovpn-folder
pvpn connect NL --account
```

## How it works

1. `POST /auth/v4/sessions` with an Android device-challenge payload → anonymous token
2. `POST /auth/v4/credentialless` → guest token with the `vpn` scope (the Android app's "Continue as guest")
3. `GET /vpn/v1/logicals` → free (Tier 0) servers with live load/score, WireGuard keys and entry IPs
4. `POST /vpn/v1/certificate` → WireGuard session certificate for a locally generated Ed25519 key (pure Python); its X25519 form is the tunnel private key
5. A wg-quick config (fixed tunnel addresses `10.2.0.2/32`, DNS `10.2.0.1`) is written and brought up via `wireguard.exe` / `wg-quick`

## Troubleshooting

- **UAC/elevation errors on Windows** → run `pvpn --version`; if it's not the latest, remove old installs (`pip uninstall pvpn`, `pvpn uninstall`) and reinstall from the latest release. The installer puts its folder first in your user PATH.
- **"no WireGuard client found"** → install WireGuard (links above); pvpn prints the exact install command for your OS.
- **Empty server list / API errors** → Proton rotates accepted app versions; bump `APP_VERSION` in [pvpn/guest.py](pvpn/guest.py) and run `pvpn guest logout` to force re-enrollment.
- **New terminal doesn't find `pvpn`** → PATH changes need a new terminal; on Linux/macOS `~/.local/bin` must be in PATH.

## Development

```bash
git clone https://github.com/ShadyF4RR/pvpn.git && cd pvpn
python pvpn.py servers            # run from source, no install needed
python -m build                    # wheel + sdist into dist/
pyinstaller --onefile --name pvpn-windows-x86_64.exe run_pvpn.py   # standalone exe
```

Releases are automated: pushing a `v*` tag builds binaries for all four platforms via [.github/workflows/release.yml](.github/workflows/release.yml) and attaches them to the GitHub Release.

## License

MIT — see [LICENSE](LICENSE). Not affiliated with Proton AG; uses the same public API flow as their open-source Android app.
