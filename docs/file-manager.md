# PS5 File Manager, Image Viewer & File Editor

Accessible from **PS5 Console → File Manager** in the sidebar (`console_files` tab in `src/components/FileManagerView.tsx`), PSPackForge provides a dedicated remote filesystem browser and asset workbench over your PS5 FTP connection.

---

## 1. Navigation & Quick Drive Shortcuts

- **Storage Drive Jump Bar**: One-click buttons for Internal SSD, Internal M.2 SSD, USB Extended Storage, and USB Drives (with live green indicators for mounted drives), plus quick `Root`, `homebrew`, and `pkg` sub-tabs for the active drive.
- **System Shortcuts**: Open `/data/shadowmount` from the **⋯** header menu, or click `/` in the breadcrumb bar to jump to Filesystem Root.
- **Breadcrumbs & Direct Path Entry**: Clickable path breadcrumb segments, an **Up** parent button, an inline edit button to type any remote PS5 path directly, and a **Bookmarks** star dropdown (`pspackforge.fm.bookmarks`) to pin and jump to favorite folders.
- **Live Filter**: Filters entries by filename, Title ID (`PPSA*` / `CUSA*`), or resolved game name.

---

## 2. Real Game Title Badge Resolution

Folders and `.exfat` / `.pkg` / `.ffpfsc` files named after Title IDs (such as `PPSA05132` or `CUSA03041`) are automatically paired with a clean platform badge (`PS5` / `PS4`), game title, and optional cover art rather than echoing raw Title IDs (`src/utils/titleLookup.ts` & `resolve_remote_titles` in `src-tauri/src/ftp.rs`).

Resolution works across three layers in priority order:

1. **Catalog Primary & Mirror IDs**: Indexes every `titleId` and secondary mirror `mirror.titleId` across both BlackBox and Overdrive.
2. **Overdrive Regional `twins` Aliases**: Resolves regional alternate IDs (e.g., EU/US/JP twins) via `snapshot.titleAliases`.
3. **Live PS5 Metadata Fallback (`ftp_resolve_remote_titles`)**: For titles not in either catalog (such as unlisted retail dumps or local homebrew), reads title names directly from PS5 FTP in `sce_sys/param.json`, `/user/appmeta/{TITLE_ID}/param.json` (preferring `localizedParameters[defaultLanguage].titleName`), or binary PSF `param.sfo` (`TITLE` key) for PS4 titles.

---

## 3. Full Remote CRUD & Safety Guards

| Operation | UI Trigger | Backend Command | Notes |
| :--- | :--- | :--- | :--- |
| **Create New File** | **New File** toolbar button | `ftp_create_file` | Includes starter templates (`Empty`, `JSON`, `INI`, `Shell (.sh)`), optional initial contents, duplicate-file check, and optional immediate open in editor |
| **Create Folder** | **New Folder** toolbar button | `ftp_create_dir` | Validates names against empty values, `.`/`..`, and slashes; ensures `/mnt/*` root is mounted |
| **Upload File / Folder** | **Upload File** / **Upload Folder** buttons | `ftp_enqueue_upload` | Queues passive binary FTP upload into the current directory |
| **Download File / Folder** | Row Download icon or Bulk **Download** | `ftp_download_file`, `ftp_download_dir` | Streams individual files or recursively downloads entire folders (including subdirectories) to a chosen host folder or your configured **PS5 File Manager Default Export Folder** in **Settings** |
| **Multi-Select & Bulk Actions** | Row checkboxes / **Select all** header | `ftp_copy_entry`, `ftp_move_entry`, `ftp_chmod_entry`, `ftp_download_dir`, `ftp_delete_remote` | Select multiple files and folders (with Shift+Click range selection) to Copy, Cut/Move, Download to Host, Send to Staging, set Permissions (`chmod`), or Delete in batch |
| **Rename / Move** | Row Pencil icon | `ftp_rename_entry` | Enter a filename to rename in place, or start with `/` to move to another directory |
| **Copy / Cut & Paste** | Row Copy / Scissors icons & Paste banner | `ftp_copy_entry`, `ftp_move_entry` | Copy or Cut one or more files and recursive folders across directories or drives (automatically detects distinct mount roots such as `/data` ↔ `/mnt/ext0` ↔ `/mnt/ext1` ↔ `/mnt/usb0` to copy+delete directly with live progress, automatic FTP fallback when PSPF Helper reports non-terminal errors, and partial-file cleanup on error) |
| **Permissions (`chmod`)** | Row Shield icon or Permissions badge | `ftp_chmod_entry` | View Unix permissions from FTP `LIST`, apply octal modes (`0755`, `0644`, `0777`, `0600`, or custom 3–4 digit octal) via `SITE CHMOD`, and optionally apply recursively to all subfolders and files |
| **Drag-and-Drop (Host ↔ PS5 & Bidirectional PS5 ↔ PS5)** | Drop host items onto File Manager / Drag any row or grip (`⋮⋮`) in either pane | `ftp_enqueue_upload`, `ftp_download_file`, `ftp_download_dir`, `ftp_move_entry` | Drop host files or folders onto File Manager to upload; drag single or multi-selected rows in either pane onto **the opposite pane**, **mounted drive buttons**, **folder rows**, **breadcrumb parent segments**, the **Up** button, or **drive sub-tabs** — release immediately to move there, or **hold hover for ~0.9s** (spring-loaded) on folders/tabs to drill down without hijacking the opposite pane |
| **Sorting, Dotfiles & Recursive Search** | Column sort pills (`Name` / `Size` / `Type` / `Perms`), **Dotfiles** toggle, **Subfolders** search toggle | `ftp_search_remote` | Sort entries ascending/descending, show or hide `.dotfiles`, and search recursively across subfolders (`max_depth=6`, `max_results=250`) |
| **Get Info & Folder Size** | Row Info icon (`i`) | `ftp_stat_dir` | Inspect full remote path (with **Copy**), Unix permissions, exact byte size, and recursive subfolder/file totals for directories |
| **Hex Peek** | Row Binary icon (`01`) | `ftp_read_hex_preview` | Read-only Hex + ASCII header inspector (first `16 KiB` or `64 KiB`) with magic-byte detection (`PKG`, `ELF`, `PFSC`, `exFAT`, `ZIP`, `7z`, `RAR`, `PNG`, `PSF`) |
| **Dual-Pane Mode** | **Dual Pane** toolbar button | `ftp_list_dir`, `ftp_copy_entry`, `ftp_move_entry`, `ftp_delete_remote`, `ftp_chmod_entry` | Side-by-side resizable Destination Pane (drag divider to resize `25%–75%`, double-click to reset `50/50`, width persisted in `pspackforge.fm.dualPaneSplitPct`) with independent drive/folder browsing, multi-select checkboxes (including Shift+Click & Select All), full batch actions (**← Copy**, **← Move**, **Copy**, **Cut**, **Paste**, **Download**, **To Staging**, **Permissions**, **Delete**), right-click context menu, drag-and-drop between panes, and automatic per-file refresh of both panes + storage capacity |
| **Right-Click Context Menu, Duplicate & Copy Path** | Right-click any row or empty folder space / `⋯` row menu | `ftp_copy_entry` | Context-sensitive menu for Open, Follow Symlink, Edit, Hex Peek, Verify SHA-256, Copy Path, Download, Send to Staging, Get Info, Copy, Cut, Duplicate (`.bak` / `(copy)`), `chmod`, Rename, Paste, Bookmark, and Delete. A clickable **PSPF Helper** status pill in the header shows when `PSPackForge-Helper.elf` (port `7773`) is online; while active, recursive Delete, Copy/Duplicate, and `SHA-256` hashing run natively on-console with live progress (`PSPF Helper` source badge in the checksum dialog) and automatic FTP fallback when offline |
| **Symlink Badges & Target Navigation** | `LINK` badge on symlink rows & **Get Info** | `ftp_list_dir` (`parse_ftp_list_line`) | Parses FTP `l` entries (`name -> target`), displays a `LINK` badge and target path, lets you click/follow to the target directory, and guards against accidental recursive download/delete |
| **SHA-256 Checksum & Local Compare** | Context menu / `⋯` menu / **Get Info → Verify SHA-256** | `ftp_compute_checksum` | Streams the remote file over FTP to compute `SHA-256` (with a confirmation prompt for files over `250 MiB`), copyable hash output, and **Compare with Local File...** verification; structured with `source: "ftp-stream" \| "ps5-elf"` for the upcoming v0.2.0 PS5 `.elf` helper |
| **Keyboard Shortcuts** | Active File Manager view | — | `Cmd/Ctrl+A` Select All · `Cmd/Ctrl+C` Copy · `Cmd/Ctrl+X` Cut · `Cmd/Ctrl+V` Paste · `F2` Rename · `Delete/Backspace` Delete · `Esc` Clear selection |
| **Delete** | Row Trash icon (with confirmation modal) | `ftp_delete_remote` | Closes the modal immediately on confirm, emits `ftp:delete_progress` to a non-blocking global banner (live removed-item count for recursive folders, active bar for single files), and auto-refreshes directory + PS5 storage capacity |
| **Uninstall Title** | **Uninstall** button / `⋯` / context menu on Title ID entries | `ps5_helper_uninstall_title` | Sends `POST /uninstall` to PSPF Helper (`:7773`) to uninstall the PS5/PS4 title via `sceAppInstUtilAppUnInstall`, with an optional checkbox to also delete the staged file or folder |
| **Install `.pkg`** | **Install** button on `.pkg` rows | `shadowmount_install_pkg` | Triggers ShadowMount+ package install directly on the PS5 |

### Protected System Paths

Destructive actions (`Delete`, `Rename/Move`, file creation overwrite) are blocked in both UI and Rust backend (`is_protected_remote_path`) for critical mount roots and system directories:
`/`, `/data`, `/mnt`, `/mnt/ext0`, `/mnt/ext1`, `/mnt/usb0`–`/mnt/usb7`, `/system`, `/system_ex`, `/dev`, and `/user`.

---

## 4. Built-In Image Viewer (`RemoteImageViewerModal`)

Clicking an image file or its **View** button opens `src/components/RemoteImageViewerModal.tsx` (backed by `ftp_read_image_file` up to `16 MiB`):

- **Supported Formats**: `.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`, `.bmp`, `.ico`, `.svg`, `.avif` — with magic-byte + extension MIME detection in `detect_image_mime`.
- **Viewer Controls**:
  - Zoom (`Fit`, `25%`, `50%`, `75%`, `100%`, `150%`, `200%`, `300%`, `400%`)
  - Rotate 90° (`0°`, `90°`, `180°`, `270°`)
  - Transparency checkerboard toggle (ideal for inspecting `icon0.png` / `pic0.png` alpha channels)
  - Previous / Next gallery navigation across all images in the current directory
  - **Edit Source** shortcut button for `.svg` files
  - Direct **Download** button
- **Footer Metadata**: Displays detected MIME type, pixel dimensions (`width × height px`), byte size, current zoom level, and rotation angle.
- **Keyboard Shortcuts**: `←` / `→` previous/next image · `+` / `=` zoom in · `-` zoom out · `0` fit to window · `Esc` close.

---

## 5. Built-In File Editor (`RemoteFileEditorModal`)

Clicking a text/config/code file or its **Edit** button opens `src/components/RemoteFileEditorModal.tsx` (backed by `ftp_read_text_file` up to `1 MiB` and `ftp_write_text_file`):

- **Editor Features**:
  - **Synchronized Line-Number Gutter** (when word wrap is off)
  - **Find & Replace** bar with match counter, **Next** match jumping, **Replace**, and **Replace All**
  - **Format JSON** button with syntax error reporting for `.json` files
  - **Word Wrap** toggle and **Reload** from PS5 button
  - **Unsaved Changes Confirmation Strip** (`Keep Editing` / `Discard` / `Save & Close`) when closing or reloading with unsaved edits
  - **Live Status Bar**: Cursor `Ln X, Col Y`, total lines, UTF-8 byte count, and shortcut hints
- **Keyboard Shortcuts**: `Cmd/Ctrl + S` save to PS5 · `Cmd/Ctrl + F` open Find & Replace · `Tab` insert 2 spaces · `Esc` close Find bar or prompt/close editor.
- **Broad Format Coverage & Binary Guard**:
  - Recognizes common config, text, log, markup, and source extensions (`.ini`, `.json`, `.txt`, `.cfg`, `.conf`, `.log`, `.xml`, `.yaml`, `.yml`, `.md`, `.sh`, `.env`, `.csv`, `.tsv`, `.toml`, `.lua`, `.py`, `.js`, `.ts`, `.tsx`, `.css`, `.html`, `.svg`, `.plist`, `.sql`, `.bat`, `.ps1`, `.c`, `.h`, `.cpp`, `.rs`, etc.) plus extensionless files (`README`, `LICENSE`, `Makefile`, `Dockerfile`, `hosts`, `fstab`).
  - Offers a fallback edit icon for unknown non-binary files up to `512 KiB` (`isEditableFallbackFile`).
  - Rejects files containing NUL (`0x00`) bytes in `read_remote_text_file` so binary files cannot be opened or corrupted as text.
