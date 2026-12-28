# PSPackForge Release Notes

User-facing release highlights and improvements for **PSPackForge**.

---

## [0.5.2] — 2026-12-27

### Added
- **3-Step Zero-USB PS5 Jailbreak & Provisioning Wizard (`Jailbreak Host` · WebKit Autoloader & ElNino)**: Streamlined both **WebKit Autoloader** and **ElNino** into an Apple-clean 3-step stepper (**1. Host** → **2. Provision** → **3. Done**) featuring live milestone tracking, gated **Continue** until Payload Manager (`:8084`) is detected, a pre-reboot **Restart PS5** button when Helper (`:7773`) comes online, a collapsible **Server Activity Log** with **Copy** and its own resizable **Pop Out** window, upstream DNS forwarding for non-Sony domains (giving your console protected internet access so Payload Manager mirrors refresh safely while all Sony update, PSN, and telemetry servers remain strictly blocked), and direct **PSPackForge Payloads Mirror** (`payloads.pspackforge.com`) installations via Payload Manager (`:8084`) with **Recommended** (**`nexHEN`** + 3s delay — bundling `kstuff-ng`, `elfldr :9021`, FTP `:2121`, and `klogsrv :3232` without double-load conflicts — alongside `PSPackForge-Helper`, `zftpd :2120`, `nanoDNS` + `bind6=::`, `ps5-ddd-bypass`, `NP Fake Signin`, `ShadowMountPlus`, and `ps5-discord-ng` always last in Load at Boot + offline `ps5-webkit-autoloader` or **ElNino Offline Media-Tab App `PSPF00014`**), **Minimal** (standalone `elfldr`, `zftpd`, `kstuff-ng` / `kstuff-ng-14xx` + 3s delay, `klogsrv`, `PSPackForge-Helper`, `ps5-sync-clock-auto`, `ps5-ddd-bypass`), and **Custom** presets.

### Improved
- **Protected Internet Access on the Local Jailbreak Host**: The built-in DNS server now forwards non-Sony domains (such as `payloads.pspackforge.com` and `github.com`) upstream to `1.1.1.1` / `8.8.8.8` for LAN devices, giving your console working internet access to refresh Payload Manager mirrors and download payloads while keeping all Sony update, PSN, and telemetry servers strictly blocked (`NXDOMAIN`).
- **ElNino Offline Media-Tab App (`PSPF00014`) Out of Beta & Dedicated Port `17773`**: Graduated **ElNino Offline (`PSPF00014`)** out of Beta and moved its loopback AppCache server to dedicated port **`17773`** so it never collides with other offline autoloaders (`18181`/`18182`/`18183`).
- **Per-Host Local Sync Cache Cleanup (`Jailbreak Host`)**: Added a **Clear (`X.X MB`)** button next to **Sync** for each jailbreak host (**WebKit Autoloader**, **ElNino**, and **WebKitty**) so you can reclaim disk space from unused local exploit bundles anytime (safely disabled while that host is running).
- **Dynamic Firmware Auto-Detection Across All Three Jailbreak Hosts**: **WebKit Autoloader**, **ElNino**, and **WebKitty** now dynamically parse their supported firmware ranges directly from each synced upstream repo (and show clean host names without hardcoded firmware numbers until synced or after clearing local cache).
- **PS5 Kernel Log (`klog :3232`) Viewer & `nexHEN` FTP Preset**: Enabled the inline **Read klog** reader and resizable **Console klog Viewer** pop-out window for **PS5** profiles (working with both `nexHEN`'s built-in `klogsrv-nxg` and standalone `klogsrv`), and updated the `:2121` FTP preset label to **`ftpsrv / nexHEN`**.
- **Automatic FTP Safety Net & Full Default `nanoDNS` Sony-Blocking Config**: Pre-configuring `/data/nanodns/nanodns.ini` before first launch (both in Step 2 provisioning and standalone **Send nanoDNS**) now writes the complete default Sony-blocking configuration (`bind6=::` IPv6 leak protection, all 8 Sony `[overrides]`, and all 6 default `[exceptions]`) whenever `nanodns.ini` is missing or has no `[overrides]` section, while preserving custom rules if already present.

### Fixed
- **PS5 Stream & Install `0x80b2116f` Fix (`PSPackForge-Helper v0.5.1`)**: Zero-padded the `sceAppInstUtilInstallByPackage` parameter structures in `PSPackForge-Helper.elf` so newer PS5 firmwares (such as `13.42` / `13.60`) no longer read trailing stack bytes as patch/slot flags and reject `.pkg` Stream & Install requests with `0x80b2116f`.
- **Crash-Proof Re-Provisioning & Automatic Superseded ELF Cleanup**: Re-running Step 2 provisioning on a console that is already jailbroken now checks running processes first (avoiding duplicate daemon launches), automatically removes superseded standalone ELFs (`kstuff-ng`, `elfldr`, `klogsrv`, and `ps5-sync-clock-auto`) from Payload Manager storage when switching to **`nexHEN`**, and queues kernel/ShellUI payloads strictly for **Load at Boot** with a 3-second delay after `nexHEN` / `kstuff-ng`, preventing kernel panics.
- **Payload Manager `v0.6.6` Upload, Mirror Refresh & Active Console Switching**: Fixed Payload Manager HTTP uploads (`POST /manage:upload`) to use `mode=new` with automatic `mode=replace` fallback, preserved `/` path separators in `POST /loadpayload:` requests, automatically refreshed Payload Manager's mirror catalog (`POST /repository_refresh`), removed the legacy **Enyutech Curated Payloads** repository if present, handled cross-source payload conflicts cleanly, and prioritized your actively selected console profile IP over background DNS detections when switching between multiple PS5s.
- **Dead-Link GitHub Report Pre-Fill & Archive.org 403 Card Copy**: Forwarded HTTP error statuses already reported on catalog mirror cards (such as `HTTP 403` on Archive.org) into the pre-filled **Detected HTTP Status** field instead of showing `N/A`, expanded live direct-mirror availability checks to up to 12 mirrors per title, updated the GitHub `dead-link.yml` **Issue Type** field so it pre-fills reliably from in-app reports, and refined the Archive.org `HTTP 403` card note so unavailable or flagged mirrors no longer display a contradictory green session-cookie hint.

---

## [0.5.1] — 2026-12-24

### Added
- **ElNino Offline Cacher & PS5 Media-Tab App Installer (`PSPF00014` · Beta)**: Added clean-room offline HTML5 AppCache caching and one-click **ElNino Offline** Media-tab app tile installation directly inside **Jailbreak Host** (main tab and Pop-Out window) for **PS5 `14.00–14.42`** — complete with a stable `/app/index.html` launcher (**Run ElNino Jailbreak** + **Launch Payload Manager Only**), firmware-version gating, trailing cache-completeness verification, user-confirmed WebKit AppCache repair, local `file:/` payload launching, a copyable `/offline/` browser cache URL, and full attribution to **BreadJS/elnino** (synced at runtime and never bundled).

### Improved
- **In-App License Agreement, Legal Notices & Installer EULA**: Added `"licenseFile": "../LICENSE"` to desktop installer packaging (displaying the **PSPackForge Source-Available License** agreement on macOS DMG and Windows MSI/NSIS installers and embedding package license metadata on Linux) alongside a new searchable **License Agreement & Legal Notices** viewer directly inside the **About** dialog for reading or copying the full `LICENSE`, `NOTICE`, and `THIRD_PARTY_NOTICES.md` documents offline, plus bundled notice files and hardened Cargo packaging metadata.
- **Dynamic Native Window Title Bar Theme Sync**: Main and pop-out windows (**Helper Jobs**, **Jailbreak Host**, and **PS4 klog**) now synchronize their native OS title bar appearance dynamically across **System**, **Light**, and **Dark** themes on macOS, Windows, and Linux.

---

## [0.5.0] — 2026-12-24

### Added
- **PS4 Console Support (GoldHEN, RPI, BinLoader, klog, WebKitty, PS4 `nanoDNS` & Wake-on-LAN)**: Select **PS4** or **PS5** when adding or editing any console profile to unlock PS4-native **Stream & Install** and title uninstalls via **Remote Package Installer (`:12800`)**, **GoldHEN BinLoader (`:9090` / `:9020`)** `.bin`/`.elf` payload injection, live **GoldHEN `klog` (`:3232`)** kernel log reading, **PS4 Rest Mode / Wake-on-LAN (`UDP 987`) & PIN Pairing (`:9295`)**, and a new **WebKitty (PS4 4.50–14.04)** mode inside **Jailbreak Host** (main tab & pop-out window) with 1-click `Disable Updates` / `PS4-Websrv` / `PS4 Helper (:7773)` / `nanoDNS (PS4)` BinLoader actions, `/data/websrv/` FTP deployment, `/cache.html` offline caching, and Sony update blocking alongside generalized PS4/PS5 console UI labels.
- **PS4 Helper Daemon (`PSPackForge-Helper-PS4.elf`)**: Added full **PSPF Helper (`:7773`)** support for jailbroken PS4 consoles—deployable with one click via GoldHEN BinLoader (`:9090`) for fast background copy, delete, SHA-256 verification, storage inspection, Wake-on-LAN account lookup, power control, title uninstalls, and a built-in **RPI (`:12800`)** server that automatically yields and falls back to any existing RPI app or payload already installed.
- **PS4 FPKG Collection Catalog Feed**: Added the **PS4 FPKG Collection** (`M3hmetSa1t/pegasus-ps4-collection-catalog`) feed with **860+ English PS4 FPKG titles** directly into the default Pegasus-DL catalog sources.
- **Live Mirror Availability Checks**: Opening a game details dialog now checks direct mirrors (including Archive.org with your connected account) and flags removed or unavailable links with clear **Available**, **Sign-in Required**, or **Unavailable** badges before you start a download.
- **In-App PS4 Help Guide & Direct GitHub Issue Reporting**: Added a dedicated **PS4 Setup & Helper** guide in **Help & How-To** (covering GoldHEN, PS4 Helper + built-in RPI, WebKitty, `klog` pop-out, and Wake-on-LAN PIN pairing) and an **Open on GitHub** button in the Feedback dialog that pre-fills bug/feature forms with sanitized diagnostics.
- **Mirror Flagging, Smart Reliability Sorting & Community-Confirmed Auto-Hiding**: Flag dead, fake, or ad-heavy mirrors directly inside any game details dialog (saved locally on your device with zero background telemetry), automatically sort working direct mirrors above external-host/unavailable/flagged links, submit sanitized dead-link reports or **Confirm (+1) on GitHub**, and automatically warn on or hide confirmed broken mirrors via hourly-synced **Community Mirror Advisories** (with one-click reveal per title and full toggles in **Settings → Catalogs**). Suggested by [@XCLR8-4000](https://github.com/XCLR8-4000) in [#1](https://github.com/PSPackForge/pspackforge-releases/issues/1).
- **Resizable PS4 `klog` Pop-Out Window**: Added **Pop Out** buttons to both the **Console & Storage** and **Payloads** `klog` panels to open a dedicated, freely resizable **PS4 klog Viewer** window with auto-refresh (`2s`/`5s`), line filtering, word wrap, auto-scroll, always-on-top pinning, and one-click copy.

### Improved
- **ElNino PS5 `14.40` & `14.42` Support**: Updated **ElNino** firmware detection and labels to support **PS5 `14.00–14.42`** (`14.00`, `14.10`, `14.20`, `14.22`, `14.23`, `14.40` & `14.42`) and improved **Sync ElNino** so new upstream firmwares are picked up immediately from `supported.js`.
- **Automatic Cover, Hero Art & Format Detection**: Catalog cards and game detail dialogs now lazily resolve missing PS4 (`CUSA`) and PS5 (`PPSA`) cover icons and full-bleed `pic0.webp` hero backgrounds, display accurate source badges (`Pegasus-DL`, `Jobee'sLair`, `Overdrive`, `BlackBox`), and automatically resolve `.binary` download extensions (`.rar`, `.zip`, `.7z`, `.pkg`, etc.) from file magic bytes upon completion.
- **Archive & Link-Lock Password Hints**: Attached common passwords (`DLPSGAME.COM`, `pippo`, and `SuperPSX`/per-release passwords) directly to their matching mirrors with one-click **Copy** in the game details dialog, and added a searchable **Common Archive & Link-Lock Passwords** reference card in **Help & How-To**.

### Fixed
- **PS5 & PS4 Helper Stability & Security Hardening**: Improved on-console download cancellation and partial-file cleanup, tightened path safety (blocking mount-root deletion, double-slash bypasses, and self-nested folder copies), escaped job text in the helper web dashboard, and prevented local Stream & Install servers from lingering after failed transfers.
- **Interactive File-Hoster Browser Capture**: Prevented verification windows for hosts like AkiraBox, 1Fichier, Filecrypt, MediaFire, and MEGA from closing prematurely before the page finishes loading.

---

## [0.4.2] — 2026-12-23

### Improved
- **ElNino Host (`PS5 14.00, 14.10, 14.20, 14.22 & 14.23`)**: Replaced the experimental Kraken / Inkjet host with **ElNino** (`BreadJS/elnino`) for automatic PS5 User's Guide jailbreaking and `elfldr` startup (`:9021`), with an option to automatically push **Payload Manager** (`pldmgr`) once `elfldr` is ready. New upstream firmware support is detected automatically whenever you click **Sync ElNino** inside the app—no PSPackForge update required.
- **Default `zftpd` (`:2120`) & Auto-Push FTP**: Set **`zftpd` (`2120`)** as the default FTP port for new PS5 profiles (listed first in FTP port presets and Settings) and enabled **Auto-push `zftpd` (`:2120`)** by default for both **WebKit Autoloader** and **ElNino** so FTP is ready automatically after jailbreaking.

---

## [0.4.1] — 2026-12-23

### Improved
- **Faster, Lighter Seasonal Celebrations**: The **Christmas**, **New Year's**, and **Independence Day** greeting banners and illustrations now fade out quickly after `3.2s–4.5s`, while the falling snow and fireworks gently dim to `45%` ambient opacity and conclude at `14s` so the app remains crisp and easy to read underneath.

---

## [0.4.0] — 2026-12-22

### Added
- **Kraken / Inkjet Host (`14.00–14.10`)**: Switch **Jailbreak Host** (main tab or pop-out window) between **WebKit Autoloader (3.00–13.60)** and **Kraken / Inkjet (14.00–14.10)** with one-click automatic updates, mode-specific controls, built-in Sony update blocking, live PS5 console & HEN health status, one-click **Load HEN** (with optional Kstuff), **Reset ShellUI**, and automatic `nanoDNS` IPv6 leak protection.
- **Seasonal Holiday Themes**: Automatically refreshes the in-app logo, Dock/Taskbar app icon, subtle Light/Dark accent tinting (top accent bar, sidebar glow, and active navigation highlight), and a brief launch celebration across 13 holidays throughout the year — including **Christmas** (snowfall, snowbank & festive tree), **New Year's** (neon dynamic year & abundant fireworks finale), **Independence Day** (red, white & blue fireworks), **Halloween** (bats, pumpkins & spooky icon), **Thanksgiving** & **Autumn** (falling maple leaves), **Valentine's Day** (hearts), **St. Patrick's Day** (shamrocks & gold), and respectful star accents for **MLK Jr. Day**, **Presidents' Day**, **Memorial Day**, **Labor Day**, and **Veterans Day** — with a single toggle in **Settings → General & Updates** to turn them off anytime.
- **Native System Menu — Check for Updates & Upgraded About / What's New Dialogs**: Added **Check for Updates…** directly to the native system menu (**PSPackForge → Check for Updates…** on macOS, **Help → Check for Updates…** on Windows & Linux), connected **About PSPackForge** to PSPackForge's redesigned About dialog featuring build number & date, author & publisher details, clickable link cards (`pspackforge.com`, `Enyutech LLC`, and GitHub), quick **Check for Updates** / **What's New** buttons, and community credits, and refreshed **What's New** with a Headline Feature spotlight and compact release selector.

### Improved
- **Resizable, Full-Parity Dual-Pane File Manager**: Upgraded the Dual-Pane **Destination Pane** to match the primary pane with checkboxes, `Shift+Click` ranges, **Select All**, `← Copy` / `← Move`, **Copy / Cut / Paste**, **Download**, **To Staging**, **Permissions**, **Delete**, right-click context menu, row-level drag-and-drop, and a draggable width splitter (`25%–75%`) remembered automatically across sessions.
- **PSPF Helper `v0.4.0`**: Hardened on-console file copy to skip read-only mount root creation (`/` and `/mnt`), enforce writable modes, safely handle symlinks, remove partial destination files on error, and guard against overlapping duplicate copy jobs to the same destination (`409 Conflict`).

### Fixed
- **Eliminated Startup Delay & Freeze While Loading Catalog**: Fixed a startup freeze while loading large game catalogs and cleaned up the **All Providers** filter list so switching tabs and browsing remain responsive from the moment the app opens.
- **File Manager Cross-Drive Multi-File Moves & Progress Accuracy**: Fixed moving multiple files or folders between internal and external PS5 drives so files transfer reliably with live progress and never leave partial files behind, refreshed both panes automatically after every copied or moved item, prevented hovering the Destination Pane from hijacking the left pane, and cleaned up duplicate filenames in the transfer banner.

---

## [0.3.0] — 2026-12-20

### Added
- **Installed Games & Homebrew View (`PS5 Console → Installed Apps`)**: Browse all installed PS5/PS4 games, external USB titles, emulator homescreen shortcuts (**PSXS5**, **PS5SX2**, **RPCS3-5 / PS5SX3**), and ShadowMount+ staged apps with resolved titles, artwork, quick filters (`All Titles`, `Games`, `Homebrew`, `Shortcuts & Symlinks`, `ShadowMount Staged`, and `Leftovers & Saves`), one-click console uninstalls, and safe cleanup of uninstalled M.2/USB stub folders with **Save Data Protection** (`/user/home/*/savedata*` is never deleted automatically).
- **Bundled Offline PlayStation Title ID Database (72,500+ Titles)**: Ships with a built-in, compressed local database of PS5 (`PPSA*`), PS4 (`CUSA*`), and homebrew Title IDs so **Installed Apps** and **File Manager** resolve game names instantaneously even when completely offline or on air-gapped networks, with automatic 7-day background updates and a one-click **Offline DB · Sync** button when online.
- **PS5 Rest Mode Detection & Wake-on-LAN (`DDP · UDP 9302`)**: Detects when your PS5 is in **Rest Mode** in **Console Services** and the **Sidebar**, adds one-click **Wake PS5** over LAN, and includes a **Wake Setup** modal supporting both **Pair via PIN (`TCP 9295`, Recommended)**—automatically probing your PS5 user profiles via **PSPF Helper** into a simple dropdown so you only enter the on-screen 8-digit PIN (or paste Base64 / `OffAct` hex IDs manually)—and manual `user-credential` token entry per saved console.
- **Redesigned Console Services, Helper Queue & Pop-Out Windows**: Replaced wrapped status pills in **Console & Storage** with a clean **Console Services** card (with one-click **Update** when your PS5 runs an older helper build, automatic Autoload slot migration from legacy `0.2.0` installs, and confirmation-guarded **Rest Mode / Reboot / Power Off** controls), a live **Helper Background Jobs** monitor supporting per-job **Cancel**, **Clear Done**, and a standalone, always-on-top-capable **Pop-Out Window** (automatically hiding duplicate global progress bars while popped out and restoring them if closed mid-transfer), plus a pinnable **Jailbreak Host** pop-out window for monitoring DNS/HTTP requests while working in other tabs (closing the main window while a pop-out is open hides it so **Main App** can restore it anytime, and closing the last pop-out exits cleanly).
- **File Manager Title Uninstall**: Right-click, open `⋯`, or click **Uninstall** on any recognized Title ID (`PPSA*` / `CUSA*`) file or folder in **File Manager** to cleanly uninstall the title from your PS5 via **PSPF Helper** (with an option to delete the staged files too).

### Improved
- **PSPF Helper `v0.3.0` Upgrade**: Upgraded the PS5 helper daemon to a multi-threaded HTTP worker pool with tighter I/O timeouts, cache-safe job polling, on-console `/storage` probing, `sceAppInstUtilAppUnInstall` support, mid-operation cancellation for copy/delete/checksum jobs, graceful self-shutdown for seamless future updates, and clean `sceSystemStateMgr` power control.

### Fixed
- **File Manager Menu Alignment & Staged Game Filtering**: Fixed the **New**, **Upload**, and **Options** dropdown menus in **File Manager** so they no longer clip behind the Sidebar when toolbar buttons wrap, and ensured retail PS5/PS4 games staged in ShadowMount+ folders stay categorized under **Games** (while remaining accessible under **ShadowMount Staged**).
- **Formatted Markdown in What's New**: The **What's New** dialog in PSPackForge (and the **What's New** section on `pspackforge.com`) now renders **bold** emphasis, *italics*, `inline code` badges, and clickable external links cleanly—and the website balances long feature summaries with a wide spotlight card and expandable descriptions.
- **One-Click Bundled PSPF Helper Deploy in Release Installers**: Fixed resource path resolution in packaged macOS, Windows, and Linux builds so **Deploy**, **Install PM**, and **Update** automatically extract and push the bundled `PSPackForge-Helper.elf` instead of asking you to browse for an `.elf` file manually.
- **Live Helper Background Jobs & Reliable Cancel**: The **Helper Background Jobs** panel updates live with inline progress while copy, delete, checksum, or download tasks run and flips immediately to **Done** or **Cancelled** upon completion; **Cancel** interrupts active on-console copy, delete, and checksum jobs and removes partial destination files (with **Console Services** prompting to update older `v0.3.0` helper builds lacking `"jobs-cancel-fs"`).
- **Installed Apps Name Resolution, Symlinks & Open-Source Lookup**: Fixed **Installed Apps** so games, external USB titles, symlinked homebrew folders, and emulator homescreen tiles display their actual titles and icons instead of Title IDs, and added **RecompStore**, **ProsperoPatches / ORBISPatches**, and **SerialStation** fallbacks for any remaining unresolved titles or missing cover art.
- **Instant Free Space Update & Fast Sleep Sync**: Switching between Internal SSD, M.2 SSD, and USB drives in **Console & Storage** updates the ShadowMount+ free-space readout immediately without needing to re-run **Connect & Test FTP**, and Console Services quickly detects when the PS5 finishes entering Rest Mode or shutting down.

---

## [0.2.0] — 2026-12-19

### Fixed
- **Live PS5 Connection Status in Sidebar**: Automatically checks PS5 availability every 15 seconds, on window focus, and on FTP connection errors so the bottom-left Sidebar indicator accurately reflects when your PS5 goes offline or wakes back up.

### Added
- **PSPF Helper & Stream & Install (No Pre-Upload)**: Run the optional **PSPF Helper** (`PSPackForge-Helper.elf`, port `7773`) on your PS5 to stream `.pkg` files straight from **Staging** or **Downloads** without copying them to `/data/pkg` first — complete with live **Pause / Resume / Cancel** and **Copy URL** controls and automatic cleanup when cancelled on the console. Deploy it in one click from **Console & Storage**, save it permanently via **Install to Payload Manager** (with **+ Boot** support), or install **PSPackForge-Helper** from `payloads.pspackforge.com` (`PSPackForge/ps5-payload-repo`). The helper shows native PS5 on-screen notifications on startup and installs, displays a live status pill in **Console & Storage** and **File Manager**, gives clear toast feedback from **Check PSPF Helper**, accelerates on-console Delete, Copy/Duplicate (with real percentage progress), and `SHA-256` verification (falling back to FTP when offline), and includes a dedicated **Help & How-To** guide with troubleshooting tips.
- **Scalable Saved PS5 Consoles List**: Replaced wrapping PS5 console pills in Settings and Console & Storage with a clean, scrollable list with port details, one-click Switch/Edit/Delete controls, and quick search when 4 or more consoles are saved.
- **Redesigned Tabbed Settings**: Reorganized **Settings** into clean categories (`General & Updates`, `Staging & Downloads`, `Account Connectors`, `Catalog Feeds`, and `PS5 Console & FTP`) with a pinned **Save Settings** button and live status badges so there's no more endless scrolling.
- **8 New Download Host Connectors**: Expanded optional Account Connectors in **Settings** and game mirror cards beyond `Archive.org` and `Vikingfile` to include `AkiraBox`, `Datanodes`, `1Fichier`, `MediaFire`, `Gofile`, `Pixeldrain`, `MEGA`, and `Filekeeper` — with clean incognito sign-in popups that never keep stale cookies after disconnecting.
- **Deep Gofile Account & Guest Integration**: Because Gofile uses passwordless email magic links and auto-generated guest sessions instead of a traditional login form, PSPackForge provides a dedicated Gofile connection modal supporting one-click free **Guest Account** creation, **Account Token / Magic Link** paste for paid subscribers, and one-click **Clear Cookie** switching between Guest and paid accounts.
- **Downloads View Redesign**: Updated Download cards to match Staging's clean layout with cover art / format icons, `PS5` / `PS4` platform badges, format and provider pills, and live progress, speed, and ETA directly below each item.
- **Workshop Guided & Advanced Modes**: Switch between a fail-safe **Guided** 3-step wizard (filters to supported formats, checks game dumps and matching update Title IDs, skips unnecessary steps for `.pkg`/images, and shows a Pre-Flight Summary) and the full single-screen **Advanced** workstation.
- **PS5 File Manager Context Menu, Bookmarks, Symlinks, Duplicate, Copy Path & SHA-256 Checksum**: Right-click files, folders, or empty space for quick actions; pin favorite PS5 folders to the path-bar Bookmarks menu; copy remote paths or duplicate files/folders in place with live progress and automatic folder refresh; inspect and follow symbolic links (`LINK`); and verify remote file `SHA-256` checksums against local files.
- **PS5 File Manager Power Tools (Dual-Pane, Sorting, Get Info, Hex Peek, Recursive Search & Shortcuts)**: Sort by Name, Size, Type, or Permissions; toggle `.dotfiles`; browse side-by-side in **Dual Pane** mode with one-click Copy/Move between panes; inspect recursive folder sizes via **Get Info**; peek binary headers with **Hex Peek**; search inside **Subfolders**; and navigate faster with `Cmd/Ctrl+A/C/X/V`, `F2`, and `Delete`.
- **Game Titles & Cover Art in Staging, FTP Queue & Progress Banners**: Displays resolved game names, platform badges (`PS5` / `PS4`), and cover art in **Staging**, **Console & Storage → FTP Transfer Queue**, and **Global Progress Banners** instead of raw Title IDs alone (keeping the exact filename or folder ID visible alongside).
- **PS5 File Manager Copy, Move, Permissions, Multi-Select & Spring-Loaded Drag-and-Drop**: Select multiple files and folders (including Shift+Click) to Copy, Cut/Move, Download recursively to your computer, send to Staging, change Unix permissions (`chmod` with recursive folder support), or Delete in batch; drag files/folders within the PS5 onto drive mounts, folders, breadcrumbs, or Up (hold ~1s to spring-open and drill down, or release to move), drag onto the export bar to save to host/Staging, or drop host files/folders onto File Manager to upload.

---

## [0.1.1] — 2026-12-17

### Added
- **What's New Modal**: Added an in-app What's New dialog that opens automatically after fresh installs or updates and can be reopened anytime from the Sidebar, About dialog, or Settings.
- **Global Live FTP Progress Banner**: Added a live PS5 upload progress bar (showing speed, ETA, percentage, and queued count) across every tab except Console & Storage.
- **Staging Folder Drill-Down**: Browse inside extracted archive folders with breadcrumb navigation to pick the exact `.pkg`, `.exfat`, or game folder you want, with wrapper-folder warnings to prevent pushing extra files.
- **Misnamed File Notices**: Displays a clear **Misnamed by source** notice in Staging when a download source serves an archive or HTML error page with the wrong filename extension.

### Fixed
- **Non-Blocking PS5 Delete Progress**: Dismisses the File Manager delete confirmation modal immediately and shows live background deletion progress in the global banner (with live item counts for folders) so you can keep using the app while large files or folders are removed.
- **Live PS5 Storage Space Updates**: Automatically refreshes mounted PS5 internal, M.2, and USB storage capacity after deleting files in File Manager, completing PS5 uploads, switching drives, or clicking Refresh.
- **Automatic File-Header Detection**: Identifies `.zip`, `.7z`, `.rar`, `.pkg`, `.exfat`, `.ffpfsc`, and HTML error pages by their file headers across Downloads, Staging, Workshop, and PS5 uploads—catching misnamed files and blocking HTML error pages before upload.
- **Live Extraction Progress & Folder Sizes**: Streams real-time byte-level progress bars and updates extracted folder sizes live in Staging during large `.7z` and `.zip` extractions.
- **Workshop `.rar` & `.7z` Support**: Enabled `.rar` and `.7z` archives alongside `.zip` directly inside Workshop.
- **Clearer RAR Password Errors**: Reports incorrect-password decryption errors cleanly in the archive password prompt.

---

## [0.1.0] — 2026-12-15

### Added
- **Multi-Source Catalog & Resumable Downloads**: Unified browser for Games and 300+ Homebrew feeds with deduplication, resumable downloads, SHA-256 verification, optional Archive.org and Vikingfile account connectors, and interactive Browser Capture for protected mirrors.
- **Built-In Archive Extraction & Staging**: Automatic and manual extraction for `.zip`, `.7z`, and `.rar` archives (including password prompts and split-part `.001`/`.01` joining), plus `64 KiB` `.exfat` disk image creation on macOS.
- **Workshop Packaging Engine**: Inspect decrypted PS5/PS4 game dumps, merge update folders, customize home-screen titles, build fake `.pkg`, `.ffpfsc`, `.ffpfs`, UFS2 `.ffpkg`, or `.exfat` outputs, and queue sequential builds straight to your PS5.
- **Multi-PS5 Console, Storage & ShadowMount+**: Manage multiple PS5 consoles, inspect live Internal SSD, M.2, and USB drive capacity, transfer via FTP, and trigger ShadowMount+ installs automatically.
- **Payloads & Built-In Jailbreak Host**: Manage PS5 Payload Manager (`8084`) and `elfldr` (`9021`), configure boot autoload sequences, and run the built-in WebKit Autoloader host (`3.00–13.60`) with Sony update blocking.
- **Remote File Manager**: Browse PS5 drives with resolved Game Title badges, preview images, edit text/INI/JSON files in-app, and transfer files with pause/resume support.
- **Signed Auto-Updates, Help & Themes**: Built-in signed self-updater, Light/Dark/System themes, searchable in-app Help & How-To guides, and one-click bug/feedback reporting.
