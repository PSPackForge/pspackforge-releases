<p align="center">
  <img src="./assets/pspackforge-logo.svg" width="128" alt="PSPackForge logo" />
</p>
<h1 align="center">PSPackForge</h1>
<p align="center">
  <a href="https://pspackforge.com/downloads"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fpspackforge.com%2Fupdates%2Flatest.json&query=%24.version&prefix=v&label=PSPackForge&color=06B6D4&style=flat-square" alt="PSPackForge latest version" /></a>
  <a href="https://payloads.pspackforge.com"><img src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fpspackforge.com%2Fdownloads%2Flatest%2Fpspackforge-helper.json&query=%24.version&label=PSPF%20Helper&color=4F46E5&style=flat-square" alt="PSPF Helper latest version" /></a>
  <a href="https://pspackforge.com/downloads"><img src="https://img.shields.io/badge/platforms-macOS%20%7C%20Windows%20%7C%20Linux-0F172A?style=flat-square" alt="Supported platforms" /></a>
  <a href="https://pspackforge.com"><img src="https://img.shields.io/badge/website-pspackforge.com-059669?style=flat-square" alt="pspackforge.com" /></a>
</p>
<p align="center">
  All-in-one PS5/PS4 package catalog, Workshop converter &amp; fake <code>.pkg</code> builder, multi-PS5 console manager, Payload Manager / <code>elfldr</code> controller, and remote PS5 File Manager.<br>
  Supports <b>macOS (Apple Silicon &amp; Intel)</b>, <b>Windows</b>, and <b>Linux</b>.
</p>

<p align="center">
  <a href="docs/catalog-and-downloads.md">Catalog &amp; Downloads</a> |
  <a href="docs/workshop-guide.md">Workshop</a> |
  <a href="docs/ps5-console-and-storage.md">Console &amp; Payloads</a> |
  <a href="docs/file-manager.md">File Manager</a> |
  <a href="docs/architecture-and-development.md">Architecture</a> |
  <a href="docs/changelog.md">Changelog</a>
</p>

---

## Why PSPackForge?

Managing jailbroken PS5 consoles usually means juggling separate catalog websites, archive extractors, packaging tools, FTP clients, and payload dashboards. PSPackForge brings the entire workflow into one native desktop application:

- **Largest Unified Catalog in One Place.** Aggregates **BlackBox**, **Overdrive**, **Pegasus-DL** (`DLPS`, `Pippo .exFAT`, `PFS`, `evoX-CoreOS`, `ZER0GAME`, `Padrino`), and **Jobee'sLair Homebrew** (`300+` PS5 apps, emulators & payloads) with **Games / Homebrew** separation and automatic `titleId` + mirror deduplication.
- **Built for Multi-Console Setups.** Save, switch between, and manage multiple jailbroken PS5 consoles from **Console & Storage**, **File Manager**, **Payloads**, **Settings**, or the **Sidebar**.
- **End-to-End Packaging & Delivery.** Download with HTTP `Range` `.part` resume and SHA-256 verification, convert or build artifacts in **Workshop** (fake `.pkg`, `.ffpfsc`, `.ffpfs`, UFS2 `.ffpkg`, `64 KiB` `.exfat`), inspect live drive capacity, and trigger **ShadowMount+** auto-installs over FTP.
- **Full Payload & Process Control.** Connect directly to **PS5 Payload Manager** (`8084`) and **`elfldr`** (`9021`) to install/uninstall payloads, start or stop running `.elf` processes, and configure **Load at Boot** sequences with custom **Start Delay** timers.

## Core Capabilities

- **Multi-Source Package Catalog (`Catalog`)** — Instant search, platform (`PS5`/`PS4`), format, provider, and genre filters; `Games` vs. `Homebrew` pills; source badges (`BB`, `OD`, `PG`, `JL`, `HB`); and copyable archive passwords. See [Catalog & Downloads](docs/catalog-and-downloads.md).
- **Resumable Downloads, Connectors & Browser Capture (`Downloads`)** — Multi-stream `.part` resume, pause/resume/cancel controls, live concurrency adjustment, SHA-256 verification, custom direct URLs, optional Archive.org & Vikingfile WebView connectors, and interactive WebView capture for browser-verified mirrors. See [Catalog & Downloads](docs/catalog-and-downloads.md).
- **Local Staging, Archive Extraction & `.exfat` Packager (`Staging`)** — Managed workspace (default `~/PSPackForge`) with recursive inspection (`eboot.bin` detection), path-traversal-safe extraction for `.zip`, `.7z`, and `.rar` archives (with encrypted archive password prompts and `.001`/`.01` split-part joining), macOS `64 KiB` `.exfat` creation (`hdiutil` + `newfs_exfat`), and one-click **Push to PS5**. See [Staging & Packaging](docs/staging-and-packaging.md).
- **Workshop (`Workshop`)** — Game folder inspection, base + update merging, custom `sce_sys/param.json` title overrides, fake `.pkg` (`pspackforge-fpkg` / `pspackforge-pkg`), `.ffpfs`/`.ffpfsc` (`pspackforge-pfs`), UFS2 `.ffpkg` (`pspackforge-ufs2`), `.exfat`, prepared folders, `.zip` archives, SHA-256 hashing, and a sequential build queue. See [Workshop & Format Conversion How-To](docs/workshop-guide.md).
- **Multi-PS5 Console, Storage & ShadowMount+ (`PS5 Console`)** — Multi-console profile switching, diagnostics for `ftpsrv` (`2121`), `zftpd` (`2120`), `etaHEN` (`1337`), or custom FTP ports; live used/free space across **Internal SSD** (`/data`), **Internal M.2 SSD** (`/mnt/ext1`), **USB Extended Storage** (`/mnt/ext0`), and **USB Drives** (`/mnt/usb0`–`/mnt/usb7`); and **ShadowMount+** (`10101`) install + rescan polling. See [PS5 Console & Storage](docs/ps5-console-and-storage.md).
- **PSPF Helper & Stream & Install (`Console & Storage`)** — Optional PS5 companion payload (`PSPackForge-Helper.elf`, port `7773`) for zero-copy HTTP `Range` `.pkg` **Stream & Install** (with Pause/Resume/Cancel, Copy URL, and no `/data/pkg` pre-upload), native on-console Delete, Copy/Duplicate, and `SHA-256` verification with automatic FTP fallback, one-click **Deploy PSPF Helper** (`elfldr`), permanent **Install to Payload Manager** (`+ Boot`), and availability in `PSPackForge/ps5-payload-repo` (`payloads.pspackforge.com`). See [PS5 Console & Storage](docs/ps5-console-and-storage.md).
- **PS5 Payloads & ELF Control (`PS5 Console → Payloads`)** — Categorized saved payloads (`Start`, `Stop`, `+ Boot`, `Install`, `Uninstall`), live `.elf` process list & termination, **Load at Boot** sequence editor with **Start Delay (`Xs`)** entries, and direct **`elfldr`** (`9021`) TCP injection. See [PS5 Console & Storage](docs/ps5-console-and-storage.md).
- **PS5 Jailbreak Host (`PS5 Console → Jailbreak Host`)** — Clean-room Rust DNS + HTTP/HTTPS User's Guide server for `ps5-webkit-autoloader` (PS5 firmwares `3.00–13.60`) with automatic Sony update blocking (`NXDOMAIN`), live request logs, and one-click `webkit-autoloader-installer.elf` and `nanodns.elf` delivery. See [PS5 Console & Storage](docs/ps5-console-and-storage.md).
- **PS5 File Manager, Image Viewer & File Editor (`PS5 Console → File Manager`)** — Remote CRUD with protected-path guards, multi-select bulk actions, Copy/Cut/Paste across drives, recursive `chmod` permissions, recursive folder downloads (with configurable **Default Export Folder** in **Settings**), Host ↔ PS5 & internal PS5 drag-and-drop, starter file templates, Game Title badges, Pause/Resume/Cancel PS5-to-host downloads, a built-in **Image Viewer** (zoom, rotate, checkerboard, gallery stepping), and a **File Editor** (line numbers, Find & Replace, JSON formatter, word wrap). See [PS5 File Manager](docs/file-manager.md).
- **In-App Help, Updates, Feedback & Themes (`Help & How-To` & `Settings`)** — Categorized, searchable in-app guides, self-hosted signed auto-updates (`startup` to `weekly` schedules), one-click **Send Feedback / Report Bug** diagnostics (`support@pspackforge.com`), instant **System / Light / Dark** theme switching, custom catalog feeds, and **About & Credits** with live OS/architecture detection.

## Setup Instructions

### PS5 Prerequisites

1. Run `kstuff`, **ShadowMount+**, and a PS5 FTP server (`ftpsrv` on `2121`, `zftpd` on `2120`, `etaHEN` on `1337`, or a custom port).
2. *(Optional, for Payloads tab)* Run **PS5 Payload Manager** (`pldmgr.elf` on port `8084`) and/or **`elfldr`** (port `9021`).
3. Open **PS5 Console → Console & Storage**, add your console(s) with IP and ports, click **Connect & Test FTP**, and select your target drive.

## Documentation

| Document | Coverage |
| :--- | :--- |
| [docs/README.md](docs/README.md) | Documentation hub and guide index |
| [docs/catalog-and-downloads.md](docs/catalog-and-downloads.md) | BlackBox, Overdrive, Pegasus-DL & Jobee'sLair adapters, Games/Homebrew split, deduplication, resumable `.part` downloads, and WebView capture |
| [docs/staging-and-packaging.md](docs/staging-and-packaging.md) | Staging directory classification, safe ZIP extraction, macOS `hdiutil`/`newfs_exfat` packager, and push workflow |
| [docs/workshop-guide.md](docs/workshop-guide.md) | Step-by-step Workshop how-to: fake `.pkg`, `.ffpfsc`/`.ffpfs`, UFS2 `.ffpkg`, `.exfat`, update merging, and queue hand-off |
| [docs/ps5-console-and-storage.md](docs/ps5-console-and-storage.md) | Multi-PS5 profiles, FTP transport, drive capacity & safety guards, ShadowMount+ API, and Payload Manager / `elfldr` control |
| [docs/file-manager.md](docs/file-manager.md) | PS5 File Manager CRUD, multi-select bulk actions, Copy/Move, recursive `chmod`, drag-and-drop, Image Viewer, and File Editor |
| [docs/architecture-and-development.md](docs/architecture-and-development.md) | Project layout, Tauri IPC commands & events, settings persistence, macOS signing/notarization, tests, and CI/CD releases |
| [docs/changelog.md](docs/changelog.md) | Release notes for `v0.1.0` |

## For Developers

<details>
<summary><i>Local development, tests &amp; production builds</i></summary>

```bash
npm install
npm test
npm run build
cargo test --manifest-path src-tauri/Cargo.toml
make -C ps5-helper test
npx tauri dev
```

Production bundles:

```bash
npx tauri build
```

Cross-platform release builds for **macOS (Apple Silicon `aarch64-apple-darwin` & Intel `x86_64-apple-darwin`)**, **Windows**, and **Linux** are automated via [`.github/workflows/release.yml`](.github/workflows/release.yml). See [Architecture & Development](docs/architecture-and-development.md) for macOS code signing and App Store Connect API Key notarization setup.

</details>

## Credits

PSPackForge is an independent, clean-room implementation written from scratch that interoperates with public protocols, HTTP/JSON feeds, and factual Title ID databases built by:

- **BlackBox** by D3ATHLY — [github.com/D3ATHLY/blackbox](https://github.com/D3ATHLY/blackbox) — Automated PS5/PS4 catalog feed (`catalogue-v2.json`)
- **Overdrive** by MyLuxy — [github.com/MyLuxy/overdrive](https://github.com/MyLuxy/overdrive) — Open-source PS5/PS4 game catalog feed & `64 KiB` exFAT packaging layout
- **Pegasus-DL** by pegasus-ps5 — [github.com/pegasus-ps5/pegasus-dl](https://github.com/pegasus-ps5/pegasus-dl) — Community PS5/PS4 catalog aggregator (`DLPS`, `Pippo .exFAT`, `PFS`, `evoX-CoreOS`, `ZER0GAME`, `Padrino`)
- **PS4 FPKG Collection Catalog** by M3hmetSa1t — [github.com/M3hmetSa1t/pegasus-ps4-collection-catalog](https://github.com/M3hmetSa1t/pegasus-ps4-collection-catalog) — MIT-licensed Pegasus-DL PS4 FPKG catalog feed (`860+` English PS4 titles)
- **Jobee'sLair** by JVK3R — [github.com/JVK3R/JobeesLair](https://github.com/JVK3R/JobeesLair) — Open-source PS5 Homebrew catalog feed (`homebrew.json`, 300+ apps, emulators & payloads)
- **ShadowMount+** by Drakmor & PS5 Homebrew Community — [github.com/drakmor](https://github.com/drakmor) — Background auto-mounter & HTTP/JSON package install API
- **PS5 Payload Manager** by itsPLK — [github.com/itsPLK/ps5-payload-manager](https://github.com/itsPLK/ps5-payload-manager) — Payload dashboard, process control & boot autoloader HTTP API (`pldmgr.elf`, port `8084`)
- **PS5 WebKit Autoloader** by itsPLK — [github.com/itsPLK/ps5-webkit-autoloader](https://github.com/itsPLK/ps5-webkit-autoloader) — Offline WebKit exploit & homescreen autoloader (PS5 `3.00–13.60`)
- **ElNino** by BreadJS, Ascend & GK1899 — [github.com/BreadJS/elnino](https://github.com/BreadJS/elnino) — Upstream PS5 WebKit exploit chain (`14.00`, `14.10`, `14.20`, `14.22`, `14.23`, `14.40`, `14.42`) synced at runtime by PSPackForge's clean-room Rust host
- **WebKitty** by ArabPixel — [github.com/ArabPixel/WebKitty](https://github.com/ArabPixel/WebKitty) — Upstream PS4 WebKit exploit host (`4.50–5.07` & `6.00–14.04`) synced at runtime by PSPackForge's clean-room Rust host
- **nanoDNS** by Drakmor — [github.com/drakmor/nanoDNS](https://github.com/drakmor/nanoDNS) — On-console DNS Sony update blocker restoring safe internet access (`127.0.0.1`)
- **elfldr & PS5 Payload SDK** by John Törnblom / ps5-payload-dev — [github.com/ps5-payload-dev/elfldr](https://github.com/ps5-payload-dev/elfldr) — ELF payload loader (port `9021`) & open-source PS5 Payload SDK powering `PSPackForge-Helper.elf` and `PSPackForge-ElNino-Installer.elf`
- **PS4 Payload SDK** by John Törnblom / ps4-payload-dev — [github.com/ps4-payload-dev/sdk](https://github.com/ps4-payload-dev/sdk) — Open-source PS4 Payload SDK powering `PSPackForge-Helper-PS4.elf`
- **zftpd** by seregonwar — [github.com/seregonwar/zftpd](https://github.com/seregonwar/zftpd) — PS5 FTP server payload (default port `2120`)
- **ftpsrv** by ps5-payload-dev — [github.com/ps5-payload-dev/ftpsrv](https://github.com/ps5-payload-dev/ftpsrv) — PS5 Payload SDK FTP server (default port `2121`)
- **etaHEN** by etaHEN Team — [github.com/etaHEN/etaHEN](https://github.com/etaHEN/etaHEN) — PS5 homebrew enabler & integrated FTP server (port `1337`)
- **PlayStation-Titles** by andshrew — [github.com/andshrew/PlayStation-Titles](https://github.com/andshrew/PlayStation-Titles) — MIT-licensed PS5 & PS4 Title ID database (`72,000+` `PPSA`/`CUSA` mappings) powering offline & online title resolution
- **RecompStore** by RecompStore Community — [recompstore.com](https://recompstore.com) — PS5 homebrew Title ID registry & icon metadata API (`recompstore.com/api/ids.php`)
- **ProsperoPatches & ORBISPatches** by 0x199 & PS5/PS4 Patch Community — [prosperopatches.com](https://prosperopatches.com) — Public PS5 (`PPSA`) & PS4 (`CUSA`) Title ID, patch metadata, and cover art lookup
- **SerialStation** — [serialstation.com](https://serialstation.com) — PlayStation Title ID & release metadata database fallback (`/v1/title-ids`)
- **chiaki-ng (DDP Wake Protocol)** by thestr4ng3r & streetpea — [github.com/streetpea/chiaki-ng](https://github.com/streetpea/chiaki-ng) — Open-source PS5 DDP Rest Mode discovery (`UDP 9302`) & PIN pairing protocol reference

PSPackForge does not incorporate or link third-party copyleft source code.

## Disclaimer

PSPackForge does not host, bundle, or distribute copyrighted game files. It is built exclusively for managing homebrew software and legally owned backups on user-controlled hardware. Use at your own risk.

## License & Copyright

© 2026 [PSPackForge](https://pspackforge.com/) · [Enyutech LLC](https://enyutech.com/). All rights reserved. Created by [David Rodriguez](https://github.com/davidsaulrodriguez).

PSPackForge is **Source-Available** under [`LICENSE`](LICENSE) (see also [`NOTICE`](NOTICE) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)): you may view the code, build/run it for personal non-commercial use and testing, and submit pull requests back to this repository. **You may not distribute forks, reuse any part of the codebase, or use it in any commercial product without prior written permission from Enyutech LLC and proper attribution.**

**Trademarks:** "PSPackForge", `pspackforge.com`, `payloads.pspackforge.com`, "Enyutech", and the PSPackForge logos/artwork are trademarks and proprietary brand assets of Enyutech LLC. No trademark license is granted except as required for factual attribution.
