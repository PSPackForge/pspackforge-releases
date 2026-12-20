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
- **Synchronized Target Selection**: Changing the active install drive in **PS5 Console** (`cards` variant) or the compact selector in **Staging**, **Downloads**, or **GameDetailModal** updates `consoleProfile.remoteHomebrewDir` and `consoleProfile.remotePkgDir`, persists `settings.json`, updates the Sidebar status readout, and refreshes the File Manager path if connected.

---

## 3. Streaming FTP Upload Queue

Managed by `FtpManager` in `src-tauri/src/ftp.rs`:

- **Single Files & Recursive Folders**: Streams `.exfat`, `.pkg`, `.ffpfsc`, or entire `PPSA*` directories over passive binary FTP (`put_with_stream`), automatically skipping `.DS_Store` and `._*` AppleDouble files while ensuring remote subdirectories exist.
- **Live Upload Telemetry & Global Progress Banner**: Emits `upload:progress` events tracking uploaded bytes, total bytes, transfer speed (bytes/sec), and ETA, with **Cancel** (`ftp_cancel_upload`) and **Remove** (`ftp_remove_upload`) actions. While uploads are active or queued, [`GlobalFtpTransferBanner`](../src/components/GlobalFtpTransferBanner.tsx) displays a live progress bar (with speed, ETA, queued count, and **View Queue** button) at the top of every view except **Console & Storage** (which already displays the full **FTP Transfer Queue**).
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
- **One-Click `nanoDNS` Delivery (`jailbreak_send_nanodns_elf`)**: Downloads `nanodns.elf` from `drakmor/nanoDNS` and pushes/installs it via `elfldr` (`9021`) or Payload Manager (`8084`) so users can switch their PS5 Primary DNS to `127.0.0.1` (`Secondary DNS: 0.0.0.0`) to restore internet access while blocking Sony servers on-console.

---

## PSPF Helper (PSPackForge companion payload · Port `7773`)

Located in [`ps5-helper/`](../ps5-helper/) and orchestrated by [`src-tauri/src/ps5_helper.rs`](../src-tauri/src/ps5_helper.rs), the optional **PSPF Helper** (`ps5-payload-dev/sdk`, port `7773` = `PSPF` on T9) accelerates PS5 console operations and enables zero-copy `.pkg` installation:

- **Three Ways to Run It**:
  - **Deploy PSPF Helper** (from **Console & Storage**): Sends `PSPackForge-Helper.elf` in memory via `elfldr` (`9021`); runs until reboot. Appears in Payload Manager's **Active Processes** as `PSPF-Helper.elf` (within FreeBSD's 19-character `ki_comm` limit) so it can be stopped or restarted cleanly.
  - **Install to Payload Manager** (`ps5_helper_install_pm`): Uploads via Payload Manager's HTTP `/manage:upload` endpoint first and automatically falls back to FTP, writing `/data/pldmgr/payloads/local/PSPackForge-Helper/PSPackForge-Helper.elf` plus a schema-2 `meta.json` (`"origin": "web_upload"`), then launches it. Appears natively in **Payload Manager** where you can launch/stop it or enable **+ Boot**.
  - **PSPackForge Payload Repo**: Also published as **`PSPackForge-Helper`** in `PSPackForge/ps5-payload-repo` (`payloads.pspackforge.com`) for direct install and updates inside Payload Manager.
- **Health Check & PS5 Notifications**: Clicking **Check PSPF Helper** (or the status pill in **File Manager**) displays a toast with the live online/offline status (`GET /health`). On the PS5, the helper shows native toast notifications via `sceKernelSendNotificationRequest` when starting (`PSPackForge Helper v0.2.0 listening on :7773`) and when starting or failing a Stream & Install task. The port defaults to `7773` and is configurable per console in **Add / Edit PS5** or **Settings → PS5 Console & FTP → PSPF Helper Port**.
- **Stream & Install `.pkg` (`ps5_helper_stream_install_pkg`)**: Serves any local `.pkg` from **Staging** or **Downloads** via an ephemeral HTTP/1.1 `Range`-capable server bound to your LAN IP and sends `POST /install-url` to the helper, which calls `libSceAppInstUtil.sprx` (`sceAppInstUtilInstallByPackage` with 3-arg `MetaInfo` / `SceAppInstallPkgInfo` / `PlayGoInfo`) directly—eliminating `/data/pkg` pre-uploads and double SSD writes. The live banner across all tabs includes **Pause / Resume** (`ps5_helper_pause_stream`, `ps5_helper_resume_stream`), **Cancel** (`ps5_helper_cancel_stream`), and **Copy URL**, and auto-clears ~`20s` after the PS5 stops reading (for example, after Cancel & Delete on the console).
- **Stream & Install Troubleshooting**: Keep PSPackForge open while streaming and allow incoming connections in your computer's firewall (on macOS: **System Settings → Network → Firewall**; in dev mode, allow `src-tauri/target/debug/pspackforge`). Error `0x80B22404` (`SCE_PLAYGO_ERROR_CORE_HTTP_STATUS_CODE_404_NOT_FOUND`) means the stream URL expired or the app restarted—trigger **Stream & Install** again. Error `0x80F00101` (`SCE_NP_DRM_CONTENT_ERROR_HEADERSIGN`) means the package header signature was rejected (a package issue or missing fake PKG patches such as `etaHEN`/`kstuff`), not a connection problem.
- **Instant On-Console File Operations**: When the helper is online, File Manager `delete`, `copy`/`duplicate`, cross-mount `move`, and `SHA-256` checksum verification automatically execute natively on the PS5 with live job progress (`/jobs/<id>`), falling back seamlessly to FTP whenever the helper is offline.
