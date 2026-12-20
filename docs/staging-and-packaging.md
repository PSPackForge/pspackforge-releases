# Staging & `.exfat` Packaging

PSPackForge keeps downloaded archives, unpacked `PPSA*` game/homebrew folders, `.pkg` files, and packaged `.exfat` images organized inside a local staging directory managed by `src-tauri/src/packager.rs` and `src/components/StagingView.tsx`.

---

## 1. Local Staging Workspace

- **Default Directory**: `~/PSPackForge` (cross-platform via `dirs::home_dir().join("PSPackForge")`), configurable anytime in **Settings**.
- **Automatic Classification (`classify_staging_path` / `sniff_file_kind` / `detect_extension_mismatch`)**: Sniffs leading magic bytes first (`0x7FCNT` `.pkg`, `EXFAT   ` `.exfat`, `PFSC` `.ffpfsc`, `PK` `.zip`, `7z` `.7z`, `Rar!` `.rar`, and `<!DOCTYPE` / `<html` error pages) before falling back to file extensions, flags misnamed files with an inline **Misnamed by source** notice explaining the true header format, and skips hidden dotfiles and in-progress `.part` files:
  - `folder`: Directory items; checks for `eboot.bin` (`hasEbootBin`) to highlight ready-to-package/ready-to-push PS5 app folders.
  - `exfat`: `.exfat` disk images.
  - `pkg`: `.pkg` package files.
  - `ffpfsc`: `.ffpfsc` and `.ffpkg` packages.
  - `archive`: `.zip`, `.7z`, and `.rar` archives.
  - `other`: Any other staged files.
- **Friendly Game Title Resolution (`StagingView.tsx` / `titleLookup.ts`)**: Automatically resolves Title IDs (`PPSA*` / `CUSA*`) and matching download filenames to their real game title, platform badge (`PS5` / `PS4`), and cover art while keeping the underlying filename/folder ID visible underneath.
- **Recursive Size Calculation & Subfolder Browsing (`list_staging_items_in`)**: Displays exact disk sizes for both files and nested folders (`dir_size_bytes`), counts nested `.pkg`/`.exfat`/`.ffpfsc` or `eboot.bin` items (`nestedPackageCount`) inside wrapper folders extracted from archives, and lets you drill down into any staged subfolder via clickable breadcrumb navigation (`StagingView.tsx`) to pick and push the exact artifact you want while blocking `..` traversal via `resolve_staging_subdir`.
- **Safe Deletion (`delete_staging_item`)**: Canonicalizes both `stagingDir` and the target path before deletion and refuses any path outside the configured staging root.

---

## 2. Built-In Archive Extraction (`.zip`, `.7z`, `.rar`) & Multi-Part Joining

- **Multi-Format Built-In Extractors (`extract_archive` / `extract_zip_archive`)**: Sniffs archive format from file magic bytes first (`detect_archive_kind` for `Rar!`, `7z`, and `PK` headers, falling back to extension so misnamed `.rar`/`.7z` files from mirrors still extract properly), then extracts `.zip` (`zip` with `aes-crypto`), `.7z` (pure-Rust `sevenz-rust` with `aes256`), and `.rar` (`unrar`, including multi-volume `.part1.rar` / `.rar`+`.r00`) archives into a subfolder named after the archive stem while validating every entry path component (`sanitize_zip_entry_path`) to block `..` traversal or rooted paths and cleaning up newly created empty folders on error.
- **Encrypted Archive Password Prompt (`ArchivePasswordModal.tsx`)**: When a `.zip`, `.7z`, or `.rar` archive requires a password (`ARCHIVE_PASSWORD_REQUIRED` / `ARCHIVE_WRONG_PASSWORD`, including RAR `File CRC error` decryption mismatches), PSPackForge prompts for the password in-app and retries extraction.
- **Multi-Part Split Joining (`join_split_archive`)**: Staged `.001` / `.01` split sets show **Join Parts** in **Staging**, streaming consecutive parts (`.001`, `.002`, ...) into the joined file and optionally auto-extracting if the joined file is `.zip`, `.7z`, or `.rar`.
- **Auto-Extract on Download (`autoExtractArchives`)**: Enabled by default in **Settings → General Settings**, automatically extracting completed `.zip`, `.7z`, and `.rar` downloads into Staging; you can also extract any staged archive manually via **Extract Archive** in the **Staging** tab.
- **Live Progress Events**: Emits `packager:progress` byte-level updates (`operation: "extract"` / `"join"`, throttled every `250ms` with extracted/total sizes and percentage) to a live progress bar in **Staging**, silently refreshing staged folder sizes every `1.5s` during extraction and automatically refreshing on completion.

---

## 3. Host-Side `64 KiB` `.exfat` Packager

Many PS5 backups and ShadowMount+ setups work cleanly with single-file `.exfat` images formatted with `64 KiB` clusters.

- **Image Sizing (`calculate_exfat_image_size`)**: Walks the source `PPSA*` folder tree (`collect_tree_stats`), calculates `64 KiB`-cluster-aligned storage per file plus directory overhead and `32 MiB` slack, and rounds up to whole `MiB` boundaries.
- **macOS Packaging Engine (`build_exfat_image` / `build_exfat_macos`)**:
  - Uses macOS `hdiutil` and `newfs_exfat` (`-c` cluster sectors for `64 KiB` clusters and a sanitized volume label up to 11 characters) to format an unpartitioned `.exfat` disk image without root privileges.
  - Copies folder contents while excluding macOS resource/metadata clutter (`.DS_Store` and `._*` AppleDouble files).
  - Streams status updates (`Creating ... MiB exFAT image`, formatting, copying, detaching, complete) via `packager:progress`.
- **Windows & Linux Behavior**: On non-macOS hosts, `build_exfat_image` explains that local `.exfat` creation requires macOS `hdiutil`/`newfs_exfat` and recommends pushing unpacked `PPSA*` folders directly over FTP (which ShadowMount+ supports natively) or using `.exfat` releases.

---

## 4. Direct Push to PS5

- **Compact Drive Selector**: `StagingView` embeds `Ps5StorageSelector` (`variant="compact"`) so you can verify or switch your active PS5 storage target (**Internal SSD**, **Internal M.2 SSD**, **USB Extended Storage**, or **USB Drive**) right above your staged items.
- **Smart Target Routing (`pushToPs5`)**: Automatically pushes `.pkg` files to the active `remotePkgDir` and `.exfat` images, `.ffpfsc` files, or `PPSA*` folders to `remoteHomebrewDir`.

---

## 5. Workshop (`WorkshopView.tsx` & `src-tauri/src/workshop.rs`)

The **Workshop** tab provides a clean-room game inspection, conversion, packaging, and sequential build queue workflow:

- **Universal Source Drop Zone & Inspector (`workshop_inspect_source`)**:
  - Accepts local folders, `.zip`/`.7z`/`.rar` archives (with magic-byte detection), `.exfat` disk images, `.ffpkg`/`.ffpfs`/`.ffpfsc` containers, and `.pkg` files via native file/folder pickers, drag-and-drop (`onDragDropEvent`), or quick-load from Staging.
  - Parses `sce_sys/param.json` (PS5) and `sce_sys/param.sfo` (PS4) for title name, `titleId`, `contentId`, and version, embeds `sce_sys/icon0.png` previews, detects `eboot.bin`, and reports `.zst`/`.lz4` compressed asset counts.
- **Conversion & Build Targets (`workshop_build_artifact`)**:
  - **Fake `.pkg` (`fpkg`, `pspackforge-fpkg` + `pspackforge-pkg`)**: Builds clean-room CNT (`0x7F434E54`) fake `.pkg` files embedding `sce_sys/param.json`, `sce_sys/param.sfo`, `sce_sys/icon0.png`, and a PFS payload image, with SHA-256 digests and optional split-file set support (`_0.pkg`, `_1.pkg`, ...).
  - **`.ffpfs` & `.ffpfsc` Images (`pspackforge-pfs`)**: Builds `64 KiB` block-aligned PFS game images (`.ffpfs`) and zlib-compressed PFSC containers (`.ffpfsc`) from decrypted folders.
  - **`.ffpkg` UFS2 Image (`pspackforge-ufs2`)**: Builds UFS2 (`32 KiB` block / `4 KiB` fragment) `.ffpkg` game images from decrypted folders.
  - **`.exfat` Image**: Configurable cluster size (`4`/`8`/`16`/`32`/`64`/`128 KiB`, default `64 KiB`) and sanitized 11-character volume label on macOS.
  - **Prepare Folder (`folder_prepare`)**: Extracts `.zip` archives or copies folders cleanly into Staging while stripping `.DS_Store` and `._*` AppleDouble files.
  - **`.zip` Archive (`zip`)**: Packs a prepared or merged game folder into a Deflate-compressed `.zip` archive in Staging.
  - **Direct to PS5 (`direct_ps5_push`)**: Streams an existing folder, image, or package directly to the active PS5 storage drive over FTP without creating an intermediate local build.
- **Update Merging & Custom PS5 Title**:
  - Optionally overlays an update/patch folder onto the base game folder before building.
  - Optionally writes a custom **Name on PS5** into `sce_sys/param.json` (`apply_custom_title_to_param_json`).
- **Sequential Build Queue & PS5 Hand-Off**:
  - Queues multiple jobs (`WorkshopJob`), supports reordering/cancellation, tracks live `workshop:progress` updates, computes SHA-256 checksums for built artifacts, and optionally hands off each finished build to **Upload to PS5** or **Upload & ShadowMount+ Install/Rescan**.
