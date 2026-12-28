# PS5 Console, Multi-Drive Storage & ShadowMount+

PSPackForge communicates directly with your PS5 over standard passive binary FTP and the ShadowMount+ HTTP/JSON API without requiring a proprietary companion server daemon beyond standard PS5 payloads.

---

## 1. Console Profile & Connection Diagnostics

Implemented in `src/components/ConsoleView.tsx`, `src/components/SettingsView.tsx`, `src-tauri/src/ftp.rs`, and `src-tauri/src/shadowmount.rs`.

- **Supported PS5 FTP Ports & Presets**:
  - `ftpsrv` — default port `2121`
  - `zftpd` — default port `2120`
  - `etaHEN` — default port `1337`
  - Custom host, port, username (default `anonymous`), and password.
- **ShadowMount+ API Port**: Configurable HTTP port (default `10101`).
- **Connection Check (`ftp_check_connection`)**: Verifies FTP login, captures the FTP server welcome banner, checks whether the active `remoteHomebrewDir` exists, and probes ShadowMount+ `/api/v1/version` readiness (`FTP + SM+` vs `Connected` badge in the sidebar).

---

## 2. Multi-Drive PS5 Storage & Install Target Selection

PS5 consoles support running/installing packages across multiple internal and external storage locations. Implemented across `src-tauri/src/ftp.rs` (`discover_storage`, `extract_mnt_root`), `src/types/transport.ts` (`isDriveMounted`, `DEFAULT_PS5_STORAGE_PRESETS`), and `src/components/Ps5StorageSelector.tsx`.

### Supported Storage Targets

| Drive ID | Label | Mount Root | Homebrew Path | PKG Path |
| :--- | :--- | :--- | :--- | :--- |
| `internal` | Internal SSD | `/data` | `/data/homebrew` | `/data/pkg` |
| `m2` | Internal M.2 SSD | `/mnt/ext1` | `/mnt/ext1/homebrew` | `/mnt/ext1/pkg` |
| `usb_ext` | USB Extended Storage | `/mnt/ext0` | `/mnt/ext0/homebrew` | `/mnt/ext0/pkg` |
| `usb0`–`usb7` | USB Drive (`usb0`–`usb7`) | `/mnt/usb0`–`/mnt/usb7` | `/mnt/usbN/homebrew` | `/mnt/usbN/pkg` |

### Accurate Mount Detection & Safety Guards

- **Why `/mnt/usb0` Doesn't False-Positive When Unplugged**: PS5 firmware pre-creates empty stub mount directories such as `/mnt/usb0` even when no exFAT/FAT32 USB drive is attached, causing bare `CWD /mnt/usb0` checks to return `250 OK`. To prevent false `Mounted` indicators, `discover_storage` also runs `LIST` and checks `homebrew/` on each mount root, and `isDriveMounted` treats `/mnt/*` targets as mounted only when `accessible && (hasContent || homebrewExists)` — otherwise marking them `Empty / Unmounted`.
- **Mount Safety Guard (`extract_mnt_root` inside `ensure_remote_dir`)**: Before uploading or creating folders inside `/mnt/*`, the backend checks that the `/mnt/<drive>` root is accessible and refuses to create files directly inside an unmounted `/mnt` stub directory on internal flash.
- **Used & Available Capacity Readout (`shadowmount::query_storage_space`)**: When ShadowMount+ (`10101`) is reachable, `discover_storage` and `ftp_check_connection` query `POST /api/v1/storage` for each mounted drive's `totalBytes`, `usedBytes`, and `availableBytes`, displaying a capacity bar and free/used breakdown in `Ps5StorageSelector` (both `cards` and `compact` variants) and `ConsoleView`, and automatically refreshing silently in the background after remote deletions (`deleteRemoteEntry`), completed FTP uploads, drive switches, and File Manager refreshes.
- **Synchronized Target Selection**: Changing the active install drive in **PS5 Console** (`cards` variant) or the compact selector in **Staging**, **Downloads**, or **GameDetailModal** updates `consoleProfile.remoteHomebrewDir` and `consoleProfile.remotePkgDir`, immediately syncs `connectionStatus.freeSpaceBytes` and `targetDirExists` in **Console Services** from the active drive (plus refreshes via `discoverPs5Storage`), persists `settings.json`, updates the Sidebar status readout, and refreshes the File Manager path if connected.

---

## 3. Streaming FTP Upload Queue

Managed by `FtpManager` in `src-tauri/src/ftp.rs`:

- **Single Files & Recursive Folders**: Streams `.exfat`, `.pkg`, `.ffpfsc`, or entire `PPSA*` directories over passive binary FTP (`put_with_stream`), automatically skipping `.DS_Store` and `._*` AppleDouble files while ensuring remote subdirectories exist.
- **Live Upload Telemetry & Global Progress Banner**: Emits `upload:progress` events tracking uploaded bytes, total bytes, transfer speed (bytes/sec), and ETA, with **Cancel** (`ftp_cancel_upload`) and **Remove** (`ftp_remove_upload`) actions. While FTP uploads, Stream & Install transfers, or on-console copy/delete jobs are running, [`GlobalFtpTransferBanner`](../src/components/GlobalFtpTransferBanner.tsx) displays live progress at the top of the workspace with quick **Console** and **Helper Jobs / Pop Out Jobs** actions to open or focus the standalone jobs monitor window.
- **Auto-Install Trigger**: When transferring a `.pkg` file with `autoInstallViaShadowmount` enabled, `FtpManager` automatically calls ShadowMount+ once the FTP upload completes.

---

## 4. ShadowMount+ HTTP/JSON API Integration

Implemented in `src-tauri/src/shadowmount.rs` (`http://<host>:<shadowmount_api_port>/api/v1`):

| Action | Endpoint | Purpose |
| :--- | :--- | :--- |
| API & Version Check | `POST /api/v1/version` | Verifies ShadowMount+ availability, API version, and capabilities |
| Trigger `.pkg` Install | `POST /api/v1/packages/install` | Installs a `.pkg` stored at a remote PS5 path and returns a `job_id` |
| Rescan Library | `POST /api/v1/scan` | Prompts ShadowMount+ to rescan homebrew directories (`Rescan PS5` button) |
| Poll Install Job | `POST /api/v1/games/storage/status` | Polls active install progress, state, `titleId`, `titleName`, and errors |

---

## PS5 Payloads & Payload Manager (`PS5 Console → Payloads`)

PSPackForge integrates with [itsPLK/ps5-payload-manager](https://github.com/itsPLK/ps5-payload-manager) (default HTTP port `8084`) and `elfldr` (default TCP port `9021`) via [`src-tauri/src/payloads.rs`](../src-tauri/src/payloads.rs) and [`src/components/PayloadsView.tsx`](../src/components/PayloadsView.tsx).

### Capabilities
- **Saved Payloads**: Lists `/list_payloads` entries across Internal (`/data/pldmgr/payloads`) and USB storage, showing running status and Load-at-Boot badges. Supports **Start** (`POST /loadpayload:<target>`), **Stop** (`POST /process_kill?pid=<pid>`), **Install Payload** (`POST /manage:upload`), and **Uninstall** (`POST /manage:delete`).
- **Running Processes**: Inspects `/processes_list` (filtering to `.elf` daemons by default, with an option to show all system processes and 3-second auto-refresh) and terminates eligible processes via `POST /process_kill?pid=<pid>`.
- **Load at Boot (Autoload)**: Reads `/get_config` and saves `/set_config` updates for `AUTOLOAD_ENABLED`, `AUTOLOAD_DELAY`, ordered `AUTOLOAD_LIST`, `AUTOLOAD_RETURN_TO_DASHBOARD`, `AUTOLOAD_RETURN_HOME`, `SCAN_USB_PAYLOADS`, `KILL_DISC_PLAYER_ON_STARTUP`, and `PAYLOAD_API_ENABLED`, plus `POST /abort` when an autoload sequence is running.
- **Direct `elfldr` Injection**: Streams a local `.elf` or `.bin` directly over TCP to `elfldr` (port `9021`) even if Payload Manager is not running yet.

---

## PS5 Jailbreak Host (`PS5 Console → Jailbreak Host`)

PSPackForge includes a clean-room Rust DNS + HTTP/HTTPS server ([`src-tauri/src/jailbreak_host.rs`](../src-tauri/src/jailbreak_host.rs), [`src/components/JailbreakHostView.tsx`](../src/components/JailbreakHostView.tsx)) for [itsPLK/ps5-webkit-autoloader](https://github.com/itsPLK/ps5-webkit-autoloader) (PS5 firmwares `3.00–13.60`):

- **Release Sync**: Downloads the latest `ps5-webkit-autoloader` release from GitHub and extracts its embedded User's Guide exploit payload in pure Rust (`extract_embedded_zip_from_host_script`).
- **NanoDNS-Style Sony & Update Blocking**: Resolves **only** `manuals.playstation.net` to your PC's LAN IP while blocking all other `*.playstation.net`, `*.playstation.com`, `*.sonyentertainmentnetwork.com`, `*.sony.com`, `*.scea.com` / `*.scee.com` / `*.scej.co.jp`, regional firmware update hosts (`fus01.*`, `feu01.*`, etc.), telemetry/analytics, and external domains with `NXDOMAIN` (no upstream forwarding).
- **Self-Signed HTTPS (`tokio-rustls` + `rcgen`)**: Serves the User's Guide exploit over HTTP/HTTPS with live `jailbreak:log` telemetry.
- **Installer ELF Delivery**: Sends `webkit-autoloader-installer.elf` straight to an already-jailbroken PS5 via `elfldr` (`9021`) or Payload Manager (`8084`).
- **One-Click `nanoDNS` Delivery (`jailbreak_send_nanodns_elf`)**: Downloads `nanodns.elf` from `drakmor/nanoDNS`, pushes/installs it via `elfldr` (`9021`) or Payload Manager (`8084`), and (when `nanodnsIpv6Guard` is enabled) automatically ensures FTP / `zftpd` (`:2120`) is running so `/data/nanodns/nanodns.ini` (`bind6=::`) is pre-configured *before* `nanoDNS` launches for IPv6 DNS leak protection.
- **3-Step Zero-USB PS5 Provisioning Wizard (`jailbreak_provision_ps5`)**: In both **WebKit Autoloader** and **ElNino** modes, a guided 3-step stepper (**1. Host** → **2. Provision** → **3. Done**) captures the console's real LAN IP (`detectedClientIp`), tracks live milestones (installer/`elfldr` served, optional pre-reboot Helper `:7773` with **Restart PS5** on WebKit Autoloader, and Payload Manager `:8084` online gating **Continue**), forwards safe non-Sony DNS queries (`1.1.1.1` / `8.8.8.8`) while strictly blocking Sony hosts, and provisions payloads directly from **PSPackForge Payloads Mirror** (`https://payloads.pspackforge.com/payloads.json`) via Payload Manager (`:8084`): **Recommended** (`nexhen` → `!3000` 3-second delay — bundling `kstuff-ng`, `elfldr-nxg :9021`, `ftpsrv-nxg :2121`, and `klogsrv-nxg :3232` without double-load conflicts — followed by `PSPackForge-Helper`, `zftpd :2120`, `nanodns` with `bind6=::`, `ps5-ddd-bypass`, `np-fake-signin`, `shadowmountplus`, and `ps5-discord-ng` always last + offline `ps5-webkit-autoloader` or **ElNino Offline Media-Tab App `PSPF00014`** on loopback port `17773`), **Minimal** (standalone `elfldr` → `zftpd` → `kstuff-ng` / `kstuff-ng-14xx` → `!3000` → `klogsrv` → `PSPackForge-Helper` → `ps5-sync-clock-auto` → `ps5-ddd-bypass`), or **Custom** selection. Includes a collapsible **Server Activity Log** with **Copy** and its own resizable **Pop Out** window (`JailbreakLogWindow.tsx`).
- **Clean-Room Jailbreak Host (`src-tauri/src/payload_server.rs`, `src-tauri/src/jailbreak_host.rs`, `src-tauri/src/elnino_offline.rs`)**: Supports automated runtime-synced host modes with per-host disk cleanup (`jailbreak_clear_assets`): **WebKit Autoloader (`3.00–13.60`)**, **ElNino (`14.00`, `14.10`, `14.20`, `14.22`, `14.23`, `14.40` & `14.42`; new firmwares auto-detected on sync)** synced at runtime from `BreadJS/elnino` via `jailbreak_elnino_sync` into `jailbreak-host/elnino/`, and **WebKitty (`PS4 4.50–14.05`; new firmwares auto-detected on sync)** synced at runtime from `ArabPixel/WebKitty` via `jailbreak_webkitty_sync` into `jailbreak-host/webkitty/` (with `text/cache-manifest` `.manifest` serving, 1-click `jailbreak_webkitty_send_bin` BinLoader actions, and `jailbreak_webkitty_deploy_websrv` FTP `/data/websrv/` upload).
- **ElNino Offline Cacher & PS5 Media-Tab App Installer (`PSPF00014` · Beta)**: In **ElNino** mode, PSPackForge serves clean-room HTML5 AppCache routes (`/offline/*` for direct PS5 browser caching and `/pspf-offline/*` for `PSPackForge-ElNino-Installer.elf`) that transform the user's runtime-synced `BreadJS/elnino` files on the fly (never bundling upstream GPL-3.0 code) to neutralize dynamic `?v=Date.now()` cache-busters, enforce a PS5 `14.00–14.42` `User-Agent` firmware gate, verify a trailing `/app/complete.json` cache sentinel, serve a stable `/app/index.html` launcher (**Run ElNino Jailbreak** + **Launch Payload Manager Only**), and stage `payloads/*.elf` locally for offline `file:/` launch via `jailbreak_send_elnino_offline_installer_elf`.

---

## PSPF Helper (PSPackForge companion payload · Port `7773`)

- **PSPF Helper, Power & Wake-on-LAN (`Console & Storage`)** & **PS4 Console Support**:
  - **Console Type (`PS5` / `PS4`)**: Each saved console profile in `ConsoleSwitcher.tsx` supports `consoleType: "ps5" | "ps4"` (`src-tauri/src/models.rs`), automatically applying PS5 (`2121`, ShadowMount+ `10101`, Payload Manager `8084`, `elfldr 9021`, PSPF Helper `7773`, DDP `UDP 9302`) or PS4 (`2121` GoldHEN FTP, Remote Package Installer `12800`, BinLoader `9090` / `9020`, GoldHEN `klog 3232`, DDP `UDP 987`) defaults.
  - **PS4 Remote Package Installer & `klog` (`src-tauri/src/ps4_rpi.rs`)**: Streams local `.pkg` files directly to PS4 RPI (`POST /api/install` on port `12800`) using the shared ephemeral HTTP/1.1 `Range` server (`start_pkg_stream_server`), supports RPI title uninstall (`POST /api/uninstall_game`), probes RPI/BinLoader/`klog` port readiness (`ps4_check_services`), reads recent kernel logs from GoldHEN `klog` (`ps4_klog_read` on TCP `3232`), and adapts **Payloads** (`PayloadsView.tsx`) into a focused **BinLoader (`.bin`/`.elf`) & Kernel Log** console for PS4 profiles.

Located in [`ps5-helper/`](../ps5-helper/) and orchestrated by [`src-tauri/src/ps5_helper.rs`](../src-tauri/src/ps5_helper.rs), the optional **PSPF Helper** (`v0.4.0`, `ps5-payload-dev/sdk`, port `7773` = `PSPF` on T9) accelerates PS5 console operations and enables zero-copy `.pkg` installation:

- **Four Lifecycle Controls (`Console Services` card in `ConsoleView.tsx`)**:
  - **Deploy** (`ps5_helper_deploy`): Sends `PSPackForge-Helper.elf` in memory via `elfldr` (`9021`); runs until reboot. Appears in Payload Manager's **Active Processes** as `PSPF-Helper.elf` (within FreeBSD's 19-character `ki_comm` limit) so it can be stopped or restarted cleanly.
  - **Install PM** (`ps5_helper_install_pm`): Uploads via Payload Manager's HTTP `/manage:upload` endpoint first and automatically falls back to FTP, writing `/data/pldmgr/payloads/local/PSPackForge-Helper/PSPackForge-Helper.elf` plus a schema-2 `meta.json` (`"origin": "web_upload"`), then launches it. Appears natively in **Payload Manager** where you can launch/stop it or enable **+ Boot**.
  - **One-Click Update** (`ps5_helper_update`): Compares the running helper version and capabilities against `BUNDLED_HELPER_VERSION` (`0.4.0`) and shows an **Update** button in **Console Services** whenever the console is running an older build. Requests `POST /shutdown` on `v0.3.0+` (or safely stops `v0.2.0` if it is the sole `payload.elf` daemon or named `PSPF-Helper.elf`), migrates any legacy `repo/pspackforge-helper` Autoload entry in-place to `local/PSPackForge-Helper`, uninstalls superseded repo helper slots via Payload Manager, uploads the new binary to `/data/pldmgr/payloads/local/PSPackForge-Helper`, and launches it. If multiple `payload.elf` daemons prevent safely stopping `v0.2.0` in-memory, PSPackForge advises you to reboot once so `v0.4.0` starts automatically in that Autoload slot.
  - **Console Power Controls & DDP Wake (`ps5_helper_power`, `ps5_helper_list_accounts`, `ps5_wake_*`)**: When `PSPF Helper v0.3.0+` is online, **Console Services** exposes confirmation-guarded **Rest Mode** (`sceSystemStateMgrEnterStandby(0)`), **Reboot** (`sceSystemStateMgrReboot`), and **Power Off** (`sceSystemStateMgrTurnOff`) controls via `POST /power`, and probes `GET /accounts` (via `sceRegMgr`) to auto-populate a **PS5 User Profile** dropdown in **Setup Wake** so users only have to pick their profile and enter the 8-digit Link Device PIN. When offline or asleep, PSPackForge probes PS5 Device Discovery Protocol (`SRCH` on UDP `9302`) to detect **Rest Mode** in **Console Services** and the **Sidebar**, and wakes the console over LAN (`WAKEUP` on UDP `9302`, implemented in [`src-tauri/src/ps5_wake.rs`](../src-tauri/src/ps5_wake.rs)) using per-console `wakeCredential` obtained either via the recommended **Pair via PIN (`TCP 9295`)** flow (AES-128-CFB128 + HMAC-SHA256 `/sie/ps5/rp/sess/rgst` supporting Base64 or 16-char `OffAct` hex Account IDs) or by pasting an existing token in **Setup Wake** / **Edit PS5**.
  - **PSPackForge Payload Repo**: Also published as **`PSPackForge-Helper`** in `PSPackForge/ps5-payload-repo` (`payloads.pspackforge.com`) for direct install and updates inside Payload Manager.
- **Multi-Threaded Background Jobs, Pop-Out Window & Cancel (`GET /jobs`, `POST /jobs/<id>/cancel`, `POST /jobs/clear`)**: The `ConsoleView.tsx` **Helper Background Jobs** card (`HelperJobsList.tsx`) and the pop-out **Helper Background Jobs** window (`HelperJobsWindow.tsx`, opened via `open_helper_jobs_window` from the jobs card header or any `GlobalFtpTransferBanner`) track active copy, extract, checksum, download, and uninstall jobs live (`750ms` active poll), with per-job **Cancel** (`ps5_helper_cancel_job`), **Clear Done** (`ps5_helper_clear_jobs`), and **Always on Top** pinning. `is_helper_update_available` also checks `"jobs-cancel-fs"` so older `v0.3.0` builds without mid-operation copy/delete/checksum cancellation are flagged for one-click **Update**.
- **Health Check & PS5 Notifications**: Clicking **Check Helper** (or the status pill in **File Manager**) displays a toast with the live online/offline status (`GET /health`). On the PS5, the helper shows native toast notifications via `sceKernelSendNotificationRequest` when starting (`PSPackForge Helper v0.4.0 listening on :7773`) and when starting or failing a Stream & Install task. The port defaults to `7773` and is configurable per console in **Add / Edit PS5** or **Settings → PS5 Console & FTP → PSPF Helper Port**.
- **Stream & Install `.pkg` (`ps5_helper_stream_install_pkg`)**: Serves any local `.pkg` from **Staging** or **Downloads** via an ephemeral HTTP/1.1 `Range`-capable server bound to your LAN IP and sends `POST /install-url` to the helper, which calls `libSceAppInstUtil.sprx` (`sceAppInstUtilInstallByPackage` with 3-arg `MetaInfo` / `SceAppInstallPkgInfo` / `PlayGoInfo`) directly—eliminating `/data/pkg` pre-uploads and double SSD writes. The live banner across all tabs includes **Pause / Resume** (`ps5_helper_pause_stream`, `ps5_helper_resume_stream`), **Cancel** (`ps5_helper_cancel_stream`), and **Copy URL**, and auto-clears ~`20s` after the PS5 stops reading (for example, after Cancel & Delete on the console).
- **Stream & Install Troubleshooting**: Keep PSPackForge open while streaming and allow incoming connections in your computer's firewall (on macOS: **System Settings → Network → Firewall**; in dev mode, allow `src-tauri/target/debug/pspackforge`). Error `0x80B22404` (`SCE_PLAYGO_ERROR_CORE_HTTP_STATUS_CODE_404_NOT_FOUND`) means the stream URL expired or the app restarted—trigger **Stream & Install** again. Error `0x80F00101` (`SCE_NP_DRM_CONTENT_ERROR_HEADERSIGN`) means the package header signature was rejected (a package issue or missing fake PKG patches such as `etaHEN`/`kstuff`), not a connection problem.
- **Instant On-Console File & Title Operations**: When the helper is online, File Manager `delete`, `copy`/`duplicate`, cross-mount `move`, `SHA-256` checksum verification, storage probing (`GET /storage`), ShadowMount+ mounts (`POST /mount`), and console title uninstalls (`POST /uninstall` -> `sceAppInstUtilAppUnInstall`) execute natively on the PS5 with automatic FTP fallback for file operations when offline.

---

## Installed Games & Homebrew (`PS5 Console → Installed Apps`)

Accessible from the sidebar (`console_apps` tab in [`src/components/InstalledAppsView.tsx`](../src/components/InstalledAppsView.tsx)) and backed by [`src-tauri/src/ftp.rs`](../src-tauri/src/ftp.rs) (`list_installed_apps`):

- **Console, External, Symlink & Emulator Discovery (`ftp_list_installed_apps`)**: Scans `/user/appmeta`, `/user/appmeta/external`, `/system_data/priv/appmeta`, `/system_data/priv/appmeta/external`, `/user/app`, `/mnt/ext*/user/app`, and ShadowMount+ staging roots (`/data/homebrew`, `/mnt/ext1/homebrew`, `/mnt/ext0/homebrew`, `/mnt/usb0/homebrew`, `/data/pkg`, including 1-level nested subfolders and symlinks), reads emulator homescreen tile registries (`PS5SX3`/`RPCS3-5` `/data/ps5sx3-game-tiles/state.txt`, `PS5SX2` `/data/PCSX2/tiles/state.txt`, and `/user/app/<tid>/mount.lnk`), resolves `param.json` / `param.sfo` titles and `icon0.png` artwork (up to `2 MiB`), consults the **Bundled Offline Title ID Database** (`72,587` PS5, PS4, and homebrew IDs embedded in `src-tauri/data/offline_title_ids.json.zip` via `src-tauri/src/title_db.rs`) for instant zero-internet resolution, and falls back to **RecompStore** (`https://recompstore.com/api/ids.php` and `/data/recompstore/ids.json`), **ProsperoPatches / ORBISPatches**, **SerialStation** (`/v1/title-ids/{id}`), and the desktop catalog snapshot for any remaining `PPSA*` / `CUSA*` titles or artwork.
- **Offline Title ID Sync (`offline_title_db_status`, `offline_title_db_refresh`)**: Automatically checks in the background on startup when the local database is older than 7 days (failing silently when offline) and persists refreshed entries to `<data_dir>/offline_title_ids_cache.json`. You can also view the cached title count and trigger an immediate update from the **Offline DB · Sync** pill in **Installed Apps**.
- **Category Filtering, Search & Cover Fallbacks**: Filter active titles by **All Titles**, **Games**, **Homebrew**, **Shortcuts & Symlinks**, or **ShadowMount Staged**, or switch to **Leftovers & Saves** to inspect uninstalled M.2/USB stub folders (`/mnt/ext*/user/app/<tid>`), orphaned patches/DLC (`patch/<tid>`, `addcont/<tid>`), inactive stage slots, and read-only PS5/PS4 Save Data (`/user/home/<uid>/savedata_prospero` & `savedata`). Cover artwork falls back from on-console `icon0.png` -> RecompStore `iconUrl` -> PSPackForge catalog `coverUrl`, and **Clean Leftover / Clean All Leftovers** deletes only app/patch/DLC/stage leftovers while keeping saved game data strictly untouched.
- **Title Uninstall (`ps5_helper_uninstall_title`)**: Uninstalls any title from the PS5 system database (`sceAppInstUtilAppUnInstall` via PSPF Helper `POST /uninstall`) with a confirmation modal and an optional **Also delete staged files** toggle to clean up the associated folder/image on internal, M.2, or USB storage in one step.
