# PS5 Console, Payloads & Jailbreak Host

PSPackForge communicates with your PS5 over standard passive binary FTP, ShadowMount+, Payload Manager, and `elfldr` — and includes a local Jailbreak Host for non-jailbroken consoles.

---

## 1. Multi-PS5 Console Profiles & FTP Setup

Save multiple jailbroken PS5 consoles and switch between them anytime from **Console & Storage**, **File Manager**, **Payloads**, **Settings**, or the **Sidebar**.

### Supported FTP Ports & Presets

| Server Payload | Default Port |
| :--- | :--- |
| **`ftpsrv`** | `2121` |
| **`zftpd`** | `2120` |
| **`etaHEN`** | `1337` |
| **Custom** | User-defined port, username (default `anonymous`), and password |

Click **Connect & Test FTP** to verify FTP login, inspect the server banner, confirm target folders, and detect **ShadowMount+** (default port `10101`).

---

## 2. Multi-Drive PS5 Storage & Safety Guards

PSPackForge can probe and target all major PS5 install locations:

| Drive | Mount Root | Homebrew Path | PKG Path |
| :--- | :--- | :--- | :--- |
| **Internal SSD** | `/data` | `/data/homebrew` | `/data/pkg` |
| **Internal M.2 SSD** | `/mnt/ext1` | `/mnt/ext1/homebrew` | `/mnt/ext1/pkg` |
| **USB Extended Storage** | `/mnt/ext0` | `/mnt/ext0/homebrew` | `/mnt/ext0/pkg` |
| **USB Drives (`usb0`–`usb7`)** | `/mnt/usb0`–`/mnt/usb7` | `/mnt/usbN/homebrew` | `/mnt/usbN/pkg` |

### Built-In Safety Protections

- **No Unmounted USB False Positives**: PS5 firmware leaves empty `/mnt/usb0` stub folders present even when a drive is unplugged. PSPackForge verifies actual drive contents before marking external drives as mounted and blocks uploads if an external `/mnt/*` drive is not mounted—so files are never accidentally written onto internal flash stubs.
- **Live Drive Capacity**: When **ShadowMount+** (`10101`) is active, PSPackForge displays total, used, and free space bars for each mounted drive.
- **Auto-Install & Rescan**: Enable **Auto-Install `.pkg` via ShadowMount+** to automatically trigger package installation on upload completion, or click **Rescan PS5** after pushing `.exfat` / `PPSA*` folders.

---

## 3. PS5 Payloads & Process Control (`PS5 Console → Payloads`)

Connect to **PS5 Payload Manager** (default HTTP port `8084`) and **`elfldr`** (default TCP port `9021`):

- **Saved Payloads**: Browse payloads stored on Internal (`/data/pldmgr/payloads`) and USB storage by category. **Start**, **Stop**, **+ Boot / In Boot**, **Install Payload** (`.elf`/`.bin`), or **Uninstall** with one click.
- **Running Processes**: Monitor active `.elf` daemons (with memory usage and optional full system-process view) and terminate running processes safely.
- **Load at Boot (Autoload)**: Configure `AUTOLOAD_ENABLED`, startup delay timers, ordered boot payload sequences, **Start Delay (`Xs`)** waits between entries, USB payload scanning, and abort active boot runs.
- **Direct `elfldr` Injection (`9021`)**: Push any local `.elf` or `.bin` payload over TCP even before Payload Manager is running.

---

## 4. PS5 Jailbreak Host (`PS5 Console → Jailbreak Host`)

Set up a non-jailbroken PS5 (firmwares **`3.00–13.60`**) without relying on external web hosts:

1. Click **Update / Sync Release** to download the latest `ps5-webkit-autoloader` bundle.
2. Confirm your **PC LAN IP** and click **Start Server**:
   - **macOS**: If standard ports (`53` / `80` / `443`) are privileged, PSPackForge binds local unprivileged ports (`1053` / `8080` / `8443`) and prompts once for `pfctl` forwarding rules (automatically cleaned up when stopped), or you can use custom ports manually.
   - **Automatic Sony Update Blocking (`NXDOMAIN`)**: Only `manuals.playstation.net` resolves to your computer. All Sony update servers, PSN, telemetry, CDN, and external domains are blocked automatically.
3. On your PS5, set **Primary DNS** to your PC's LAN IP and **Secondary DNS** to `0.0.0.0`, then open **Settings → User's Guide** to install WebKit Autoloader to your homescreen.
4. **Already Jailbroken Consoles & `nanoDNS`**:
   - Push `webkit-autoloader-installer.elf` straight to `elfldr` (`9021`) or **Payload Manager** (`8084`) without changing DNS.
   - Use the one-click **`nanoDNS` (`nanodns.elf`)** installer button to deploy `drakmor/nanoDNS` onto your PS5—then switch your PS5 Primary DNS to `127.0.0.1` (`Secondary DNS: 0.0.0.0`) to restore internet connectivity on-console while continuing to block Sony update servers.
