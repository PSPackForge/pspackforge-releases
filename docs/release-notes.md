# PSPackForge Release Notes

User-facing release highlights and improvements for **PSPackForge**.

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
