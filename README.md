<p align="center">
  <img src="./assets/pspackforge-logo.svg" width="128" alt="PSPackForge logo" />
</p>
<h1 align="center">PSPackForge</h1>
<p align="center">
  All-in-one PS5/PS4 package catalog, Workshop converter &amp; fake <code>.pkg</code> builder, multi-PS5 console manager, Payload Manager / <code>elfldr</code> controller, Jailbreak Host, and remote PS5 File Manager.<br>
  Supports <b>macOS (Apple Silicon &amp; Intel)</b>, <b>Windows</b>, and <b>Linux</b>.
</p>

<p align="center">
  <a href="https://pspackforge.com"><b>Download at pspackforge.com</b></a> •
  <a href="docs/README.md">Documentation</a> •
  <a href="docs/changelog.md">Changelog</a> •
  <a href="../../issues">Report an Issue</a>
</p>

---

## Download & Installation

Official installers and automatic signed updates for **macOS (Apple Silicon & Intel)**, **Windows**, and **Linux** are distributed exclusively at:

> **[https://pspackforge.com](https://pspackforge.com)**

PSPackForge includes a built-in updater under **Settings → Application Updates** with configurable update checks (*On launch*, *Hourly*, *Every 6h*, *Every 12h*, *Daily*, or *Weekly*) and optional one-click in-place installation.

---

## Why PSPackForge?

Managing jailbroken PS5 consoles usually means juggling separate catalog websites, archive extractors, packaging utilities, FTP clients, and payload dashboards. PSPackForge brings the entire workflow into one native desktop app:

- **Unified Package Catalog.** Browse **BlackBox**, **Overdrive**, **Pegasus-DL** (`DLPS`, `Pippo .exFAT`, `PFS`, `evoX-CoreOS`, `ZER0GAME`, `Padrino`), and **Jobee'sLair Homebrew** (`300+` PS5 apps, emulators & payloads) with clean **Games / Homebrew** separation and automatic duplicate merging.
- **Built for Multi-Console Setups.** Save, switch between, and manage multiple jailbroken PS5 consoles from **Console & Storage**, **File Manager**, **Payloads**, **Settings**, or the **Sidebar**.
- **End-to-End Packaging & Delivery.** Download with pause/resume and SHA-256 verification, extract `.zip`, `.7z`, and `.rar` archives (with encrypted archive prompts and `.001`/`.01` split joining), convert or build packages in **Workshop** (fake `.pkg`, `.ffpfsc`, `.ffpfs`, UFS2 `.ffpkg`, `64 KiB` `.exfat`), inspect live drive capacity, and trigger **ShadowMount+** auto-installs over FTP.
- **Full Payload & Process Control.** Connect directly to **PS5 Payload Manager** (`8084`) and **`elfldr`** (`9021`) to install or remove payloads, start or stop running `.elf` processes, and configure **Load at Boot** sequences with custom **Start Delay** timers.
- **Fresh-Console Jailbreak Host.** Host **`ps5-webkit-autoloader`** (`3.00–13.60`) locally over DNS + HTTP/HTTPS with automatic Sony update domain blocking and one-click `nanoDNS` payload delivery.

---

## Core Capabilities

- **Multi-Source Package Catalog (`Catalog`)** — Instant search, platform (`PS5`/`PS4`), format, provider, and genre filters; `Games` vs. `Homebrew` pills; source badges (`BB`, `OD`, `PG`, `JL`, `HB`); and copyable archive passwords. See [Catalog & Downloads](docs/catalog-and-downloads.md).
- **Resumable Downloads & Optional Connectors (`Downloads`)** — Resumable `.part` downloads, live concurrency adjustments, SHA-256 verification, custom direct URLs, optional **Archive.org** & **Vikingfile** sign-in connectors, and browser verification capture. See [Catalog & Downloads](docs/catalog-and-downloads.md).
- **Local Staging, Archive Extraction & `.exfat` Packager (`Staging`)** — Managed local folder (default `~/PSPackForge`) with game/app detection, built-in `.zip` / `.7z` / `.rar` extraction (including password prompts and `.001` / `.01` part joining), macOS `64 KiB` `.exfat` creation, and one-click **Push to PS5**. See [Staging & Packaging](docs/staging-and-packaging.md).
- **Workshop (`Workshop`)** — Inspect game folders and packages, merge update folders, customize the PS5 display title, build fake `.pkg`, `.ffpfs`/`.ffpfsc`, UFS2 `.ffpkg`, `.exfat`, prepared folders, or `.zip` archives, verify SHA-256 checksums, and run a sequential build queue. See [Workshop How-To](docs/workshop-guide.md).
- **Multi-PS5 Console, Storage & ShadowMount+ (`PS5 Console → Console & Storage`)** — Multi-console switching, diagnostics for `ftpsrv` (`2121`), `zftpd` (`2120`), `etaHEN` (`1337`), or custom FTP ports; live used/free capacity across **Internal SSD**, **Internal M.2 SSD**, **USB Extended Storage**, and **USB Drives**; and **ShadowMount+** (`10101`) install + rescan. See [PS5 Console & Storage](docs/ps5-console-and-storage.md).
- **PS5 Payloads & ELF Control (`PS5 Console → Payloads`)** — Categorized saved payloads (`Start`, `Stop`, `+ Boot`, `Install`, `Uninstall`), live `.elf` process manager, **Load at Boot** ordering with **Start Delay (`Xs`)** timers, and direct **`elfldr`** (`9021`) injection. See [PS5 Console & Storage](docs/ps5-console-and-storage.md).
- **PS5 Jailbreak Host (`PS5 Console → Jailbreak Host`)** — Local DNS + HTTP/HTTPS User's Guide host for `ps5-webkit-autoloader` (`3.00–13.60`) with automatic Sony update blocking, live activity logs, and one-click installer / `nanoDNS` ELF delivery. See [PS5 Console & Storage](docs/ps5-console-and-storage.md).
- **PS5 File Manager, Image Viewer & File Editor (`PS5 Console → File Manager`)** — Remote file CRUD with system-path safety guards, starter file templates, Game Title badges, Pause/Resume/Cancel PS5 downloads, a built-in **Image Viewer**, and a **File Editor**. See [PS5 File Manager](docs/file-manager.md).
- **Help, Feedback & Themes (`Help & How-To` & `Settings`)** — Searchable in-app guides, **System / Light / Dark** themes, and an integrated **Send Feedback / Report Bug** modal (`support@pspackforge.com`).

---

## PS5 Quick Setup

1. On your jailbroken PS5, run `kstuff`, **ShadowMount+**, and an FTP server (`ftpsrv` on `2121`, `zftpd` on `2120`, `etaHEN` on `1337`, or a custom port).
2. *(Optional, for Payloads tab)* Run **PS5 Payload Manager** (`pldmgr.elf` on port `8084`) and/or **`elfldr`** (port `9021`).
3. In PSPackForge, open **PS5 Console → Console & Storage**, add your console's IP and port, click **Connect & Test FTP**, and choose your install drive.
4. *(For non-jailbroken PS5s on firmware `3.00–13.60`)* Open **PS5 Console → Jailbreak Host** to sync `ps5-webkit-autoloader`, start the local DNS/User's Guide server, and install WebKit Autoloader from **Settings → User's Guide**.

---

## Documentation

| Guide | Coverage |
| :--- | :--- |
| [docs/README.md](docs/README.md) | Documentation hub and guide index |
| [docs/catalog-and-downloads.md](docs/catalog-and-downloads.md) | Package feeds, Games/Homebrew split, optional Archive.org/Vikingfile connectors, resumable downloads & browser capture |
| [docs/staging-and-packaging.md](docs/staging-and-packaging.md) | Staging workspace (`~/PSPackForge`), `.zip`/`.7z`/`.rar` extraction, encrypted prompts, `.001` joining, `64 KiB` `.exfat` creation & PS5 push |
| [docs/workshop-guide.md](docs/workshop-guide.md) | Step-by-step Workshop guide: inspecting games, merging updates, custom titles, converting formats & build queue |
| [docs/ps5-console-and-storage.md](docs/ps5-console-and-storage.md) | Multi-PS5 profiles, FTP diagnostics, drive capacity, ShadowMount+, Payload Manager, `elfldr`, Jailbreak Host & `nanoDNS` |
| [docs/file-manager.md](docs/file-manager.md) | Remote File Manager CRUD, Game Title resolution, Image Viewer, File Editor & file templates |
| [docs/changelog.md](docs/changelog.md) | Release notes and version history |

---

## Bug Reports & Support

Found a bug or have a feature suggestion?

- **Open an issue** in this repository's **Issues** tab using the bug report or feature request template.
- **Or use the app directly**: click **Send Feedback / Report Bug** in PSPackForge's **Help & How-To** or **Settings** page to copy sanitized diagnostics or email `support@pspackforge.com`.

> Please **never** post private cookies, passwords, console IPs you do not wish to share publicly, or links to copyrighted files in public issues.

---

## Credits

PSPackForge integrates with open community formats and PS5 homebrew projects built by:

- **BlackBox** by D3ATHLY — [github.com/D3ATHLY/blackbox](https://github.com/D3ATHLY/blackbox)
- **Overdrive** by MyLuxy — [github.com/MyLuxy/overdrive](https://github.com/MyLuxy/overdrive)
- **Pegasus-DL** by pegasus-ps5 — [github.com/pegasus-ps5/pegasus-dl](https://github.com/pegasus-ps5/pegasus-dl)
- **Jobee'sLair** by JVK3R — [github.com/JVK3R/JobeesLair](https://github.com/JVK3R/JobeesLair)
- **ShadowMount+** by Drakmor & PS5 Homebrew Community — [github.com/drakmor](https://github.com/drakmor)
- **nanoDNS** by Drakmor — [github.com/drakmor/nanoDNS](https://github.com/drakmor/nanoDNS)
- **PS5 Payload Manager** by itsPLK — [github.com/itsPLK/ps5-payload-manager](https://github.com/itsPLK/ps5-payload-manager)
- **PS5 WebKit Autoloader** by itsPLK — [github.com/itsPLK/ps5-webkit-autoloader](https://github.com/itsPLK/ps5-webkit-autoloader)
- **elfldr & PS5 Payload SDK** by John Törnblom / ps5-payload-dev — [github.com/ps5-payload-dev/elfldr](https://github.com/ps5-payload-dev/elfldr)
- **zftpd** by seregonwar — [github.com/seregonwar/zftpd](https://github.com/seregonwar/zftpd)
- **ftpsrv** by ps5-payload-dev — [github.com/ps5-payload-dev/ftpsrv](https://github.com/ps5-payload-dev/ftpsrv)
- **etaHEN** by etaHEN Team — [github.com/etaHEN/etaHEN](https://github.com/etaHEN/etaHEN)

## Disclaimer

PSPackForge does not host, bundle, or distribute copyrighted game files. It is built exclusively for managing homebrew software and legally owned backups on user-controlled hardware. Use at your own risk.

## Copyright

© 2026 **PSPackForge** ([pspackforge.com](https://pspackforge.com)). All rights reserved. Developed and published by **[Enyutech LLC](https://enyutech.com)**. See [`LICENSE`](LICENSE) for end-user license and distribution terms.
