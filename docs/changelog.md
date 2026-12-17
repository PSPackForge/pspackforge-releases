# PSPackForge Changelog

All notable user-facing releases and features for **PSPackForge**. Official downloads are available at **[pspackforge.com](https://pspackforge.com)**.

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

## [0.1.0] — Initial Release

### Multi-Source Catalog & Downloads
- **Unified Feeds**: Added **BlackBox** (`BB`), **Overdrive** (`OD`), **Pegasus-DL** (`DLPS`, `Pippo .exFAT`, `PFS`, `evoX-CoreOS`, `ZER0GAME`, `Padrino` — `PG`), **Jobee'sLair Homebrew** (`300+` open-source PS5 apps, emulators & payloads — `JL`), and customizable catalog URLs.
- **Games / Homebrew Separation & Smart Merging**: Added `All / Games / Homebrew` filters, `HB` badges, regional twin matching, duplicate mirror merging, and copyable archive passwords.
- **Resumable Downloads**: Added `.part` byte-range resume, live **Max Concurrent Downloads** changes, SHA-256 verification, direct custom URL queueing, optional auto-upload to PS5, and browser verification capture.
- **Optional Account Connectors**: Added optional **Archive.org** & **Vikingfile** sign-in in **Settings → Account Connectors** (and inline on mirror cards) using local session cookies only, resolving Archive.org `HTTP 403` login requirements.

### Staging, Archive Extraction & Workshop
- **Staging & Built-In Extractors**: Added local workspace scanning (`~/PSPackForge`), path-safe `.zip`, `.7z`, and `.rar` extraction (including encrypted archive password prompts and `.001`/`.01` split-part joining), an **Auto-Extract Archives** preference, and macOS `64 KiB` `.exfat` packaging.
- **Workshop & Build Queue**: Added universal drag-and-drop source inspection (PS5/PS4 folders, `.pkg`, `.zip`, `.exfat`, `.ffpfsc`, `.ffpfs`, `.ffpkg`), Base + Update merging, custom PS5 home-screen title overrides, multi-format conversion, SHA-256 output digests, and a sequential build queue with automatic PS5 hand-off.

### Multi-PS5 Console, Payloads & Jailbreak Host
- **Multi-PS5 Profiles & Storage**: Save and switch multiple PS5 consoles across the app; auto-detect **Internal SSD**, **Internal M.2 SSD**, **USB Extended Storage**, and **USB Drives** with mount-safety guards, live capacity bars, `ftpsrv`/`zftpd`/`etaHEN`/custom FTP support, and **ShadowMount+** auto-install & rescan.
- **Payloads & Process Control**: Added **PS5 Payload Manager** (`8084`) and **`elfldr`** (`9021`) integration for installing/removing payloads, starting/stopping `.elf` daemons, managing **Load at Boot** sequences with **Start Delay (`Xs`)** timers, and sending local `.elf`/`.bin` payloads.
- **Jailbreak Host & `nanoDNS`**: Added a local DNS + HTTP/HTTPS User's Guide host for `ps5-webkit-autoloader` (PS5 firmwares `3.00–13.60`) with automatic Sony update blocking (`NXDOMAIN`), live request logs, and one-click `webkit-autoloader-installer.elf` and `nanodns.elf` delivery.

### File Manager, Updates, Help & Feedback
- **PS5 File Manager**: Added full remote file CRUD with protected-system-path guards, starter file templates, resolved Game Title badges, Pause/Resume/Cancel console downloads, a built-in **Image Viewer**, and a **File Editor**.
- **Self-Hosted Auto-Updates**: Added configurable update checks (*On launch*, *Hourly*, *Every 6h*, *Every 12h*, *Daily*, *Weekly*), optional automatic install, and manual update checks under **Settings → Application Updates**.
- **In-App Help, Themes & Bug Reports**: Added categorized searchable **Help & How-To** guides, instant **System / Light / Dark** themes, and **Send Feedback / Report Bug** with sanitized diagnostics (`support@pspackforge.com`).
