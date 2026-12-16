# Staging, Archive Extraction & `.exfat` Packaging

PSPackForge keeps downloaded archives, unpacked `PPSA*` folders, `.pkg` packages, and `.exfat` disk images organized inside your local **Staging** folder (default: `~/PSPackForge`, configurable in **Settings**).

---

## 1. Staging Workspace

The **Staging** tab automatically scans your workspace and groups items by type:

- **Folders**: Highlights ready-to-run game/app folders (detecting `eboot.bin` automatically).
- **Images & Packages**: Shows `.exfat`, `.pkg`, `.ffpfsc`, `.ffpfs`, and `.ffpkg` files with exact disk sizes.
- **Archives & Split Sets**: Recognizes `.zip`, `.7z`, `.rar` (including multi-volume `.part1.rar` / `.r00`), and `.001` / `.01` split files.

From any item you can **Open in Workshop**, **Extract Archive**, **Join Parts**, **Build `.exfat`**, **Push to PS5**, or **Delete**.

---

## 2. Built-In Archive Extraction & Split-Part Joining

- **Supported Formats**: Extract `.zip`, `.7z`, and `.rar` archives natively inside PSPackForge without external tools—including multi-volume `.part1.rar` or `.rar` + `.r00` sets.
- **Encrypted Archives**: When an encrypted `.zip`, `.7z`, or `.rar` archive requires a password, PSPackForge opens an in-app password prompt before extracting.
- **Multi-Part Split Joining (`.001` / `.01`)**: Select the `.001` (or `.01`) part in **Staging** and click **Join Parts** to reassemble all sequential parts (`.001`, `.002`, ...) into one file. If the reassembled file is a `.zip`, `.7z`, or `.rar` archive, PSPackForge can unpack it automatically.
- **Auto-Extract Setting**: Toggle **Auto-Extract Archives after Download** in **Settings** if you prefer downloads to stay compressed until you extract them manually.

---

## 3. Host-Side `64 KiB` `.exfat` Packager

Many PS5 homebrew and ShadowMount+ setups work best with single-file `.exfat` images formatted with `64 KiB` clusters.

- **macOS Native Builder**: Select a `PPSA*` folder in **Staging** (or **Workshop**) and build a `64 KiB`-cluster-aligned `.exfat` disk image without needing administrator privileges or manual Disk Utility commands. macOS clutter files (`.DS_Store` and `._*`) are excluded automatically.
- **Windows & Linux**: Local single-file `.exfat` formatting is currently macOS-only. On Windows and Linux, you can push unpacked `PPSA*` folders directly over FTP (supported natively by ShadowMount+), download `.exfat` releases, or convert to `.ffpfsc` / `.ffpfs` / `.ffpkg` / `.pkg` in **Workshop**.

---

## 4. Direct Push to PS5

The compact storage selector at the top of **Staging** lets you switch between your **Internal SSD**, **Internal M.2 SSD**, **USB Extended Storage**, or **USB Drives** and push items immediately:

- `.pkg` files upload to your selected drive's `pkg` folder.
- `.exfat`, `.ffpfsc`, `.ffpfs`, `.ffpkg`, and `PPSA*` folders upload to your selected drive's `homebrew` folder.
