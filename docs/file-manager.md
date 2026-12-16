# PS5 File Manager, Image Viewer & File Editor

Open **PS5 Console → File Manager** to browse, inspect, edit, download, and manage files directly on your connected PS5 console.

---

## 1. Navigation & Quick Shortcuts

- **Drive Jump Bar**: Switch straight between **Internal SSD** (`/data`), **Internal M.2 SSD** (`/mnt/ext1`), **USB Extended Storage** (`/mnt/ext0`), and connected **USB Drives** (with green mount indicators) plus quick `Root`, `homebrew`, and `pkg` sub-tabs.
- **System Shortcuts**: One-click jumps to `/data/shadowmount` and `/` (Filesystem Root).
- **Breadcrumbs & Direct Path Bar**: Click any path segment, navigate **Up**, or type a remote PS5 path directly.
- **Instant Filter**: Filter folders and files by filename, Title ID (`PPSA*` / `CUSA*`), or resolved game title.

---

## 2. Real Game Title Badges

Folders and `.exfat` / `.pkg` / `.ffpfsc` files named by Title ID (such as `PPSA05132` or `CUSA03041`) display readable **PS5 / PS4** platform badges, full game titles, and cover thumbnails resolved from enabled catalogs, regional twin aliases, and live PS5 metadata (`sce_sys/param.json`, `/user/appmeta/`, or `param.sfo`).

---

## 3. File Actions & System Protection

- **Create New File**: Choose from starter templates (**Empty**, **JSON**, **INI**, **Shell `.sh`**), enter optional initial contents, and open straight in the File Editor.
- **Create Folder**, **Upload File / Folder**, **Rename / Move**, **Delete** (with confirmation), and **Install `.pkg`** (via ShadowMount+).
- **Resumable PS5-to-PC Downloads**: Download remote files with live speed/progress, **Pause**, **Resume** (FTP `REST`), and **Cancel**.

### Protected System Paths

To prevent accidental console damage, **Delete**, **Rename/Move**, and file overwrites are blocked on critical system roots and mount points (`/`, `/data`, `/mnt`, `/mnt/ext0`, `/mnt/ext1`, `/mnt/usb0`–`/mnt/usb7`, `/system`, `/system_ex`, `/dev`, and `/user`).

---

## 4. Built-In Image Viewer

Click any image (`.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`, `.bmp`, `.ico`, `.svg`, `.avif`, up to `16 MiB`) to inspect it without downloading first:

- **Controls**: Zoom (`Fit`, `25%–400%`), rotate 90°, toggle transparency checkerboard (ideal for `icon0.png` / `pic0.png`), step through adjacent images, jump to source editor for `.svg` files, or download to disk.
- **Keyboard Shortcuts**: `←` / `→` previous or next image · `+` / `=` zoom in · `-` zoom out · `0` fit to window · `Esc` close.

---

## 5. Built-In File Editor

Click any config, script, log, or text file (up to `1 MiB`) to edit directly on your PS5:

- **Tools**: Synchronized line numbers, **Find & Replace**, **Format JSON** validation, **Word Wrap**, **Reload**, and an unsaved-changes confirmation guard.
- **Binary Safety Guard**: Binary files are detected automatically and prevented from opening or saving as text so assets cannot be corrupted.
- **Keyboard Shortcuts**: `Cmd/Ctrl + S` save to PS5 · `Cmd/Ctrl + F` Find & Replace · `Tab` insert 2 spaces · `Esc` close Find bar or editor.
