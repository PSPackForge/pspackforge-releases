# Workshop & Format Conversion How-To

PSPackForge's **Workshop** tab ([`WorkshopView.tsx`](../src/components/WorkshopView.tsx)) lets you inspect decrypted game folders, archives, `.pkg` files, and disk/container images, merge update folders, customize the PS5 home-screen title, build fake `.pkg` packages or filesystem images, and queue sequential builds straight to your PS5.

Use the **Guided | Advanced** toggle in the Workshop header (`pspackforge.workshop.mode`) to switch between:
- **Guided Mode**: A 3-step wizard (*1. Pick Source → 2. Merge & Title → 3. Format & Hand-off*) with strict fail-safe guardrails: filters Staging quick-load and file pickers to supported formats (`.zip`, `.7z`, `.rar`, `.pkg`, `.exfat`, `.ffpkg`, `.ffpfs`, `.ffpfsc`), blocks incomplete/wrapper folders missing `param.json`/`param.sfo`/`eboot.bin`, skips Step 2 automatically for pre-built `.pkg`/images, verifies matching Title IDs on update folders, blocks builds/pushes when PS5 is disconnected, and shows a Pre-Flight Summary before starting.
- **Advanced Mode**: The full single-screen power-user workstation with all 8 output format tiles, exFAT volume label and cluster size controls, update merge, title override, and sequential build queue.

You can also view this guide inside the app anytime under **Help & How-To** in the sidebar.

---

## 1. Loading a Source

1. Open **Workshop** in the sidebar (or click **Workshop** on any item in **Staging**).
2. Load an input using one of three ways:
   - **Drag & Drop** a folder, `.zip`, `.7z`, `.rar`, `.pkg`, `.exfat`, `.ffpkg`, `.ffpfs`, or `.ffpfsc` file into the **Universal Source Drop Zone**.
   - Click **Select Folder** or **Select File**.
   - Click any chip under **Quick-load from Staging**.
3. Workshop automatically inspects the source (`workshop_inspect_source`):
   - **PS5 Folders**: Reads `sce_sys/param.json` (`titleName`, `titleId`, `contentId`, version), `sce_sys/icon0.png`, `eboot.bin`, and `.zst`/`.lz4` compressed asset counts.
   - **PS4 Folders**: Reads `sce_sys/param.sfo` (`TITLE`, `TITLE_ID`, `APP_VER`/`VERSION`) and `sce_sys/icon0.png`.
   - **`.pkg` & Split-`.pkg` Sets**: Uses `pspackforge-pkg` (`parse_pkg_file`) to read the `0x7F434E54` CNT header, `Content ID`, `Title ID`, entry count, and numbered split parts (`*_0.pkg`, `*_1.pkg`, ...).
   - **`.ffpfs` / `.ffpfsc` / `.ffpkg`**: Uses `pspackforge-pfs` and `pspackforge-ufs2` to validate superblock headers and report block/size metadata.

---

## 2. Choosing a Target Format

| Target | Output | Engine Crate | When to Use |
| :--- | :--- | :--- | :--- |
| **Fake `.pkg`** (`fpkg`) | `.pkg` | `pspackforge-fpkg` + `pspackforge-pkg` | Build a clean-room CNT (`0x7F434E54`) fake `.pkg` embedding `param.json`/`param.sfo`, `icon0.png`, and a PFS payload image, with SHA-256 header digests. |
| **`.ffpfsc` Image** (`ffpfsc`) | `.ffpfsc` | `pspackforge-pfs` | Build a zlib-compressed `64 KiB` block PFSC container for smaller storage footprints on external drives. |
| **`.ffpfs` Image** (`ffpfs`) | `.ffpfs` | `pspackforge-pfs` | Build an uncompressed `64 KiB` block-aligned PFS image with zero decompression overhead. |
| **`.ffpkg` (UFS2)** (`ffpkg`) | `.ffpkg` | `pspackforge-ufs2` | Build a UFS2 (`32 KiB` block / `4 KiB` fragment) game image from a decrypted folder. |
| **`.exFAT` Image** (`exfat`) | `.exfat` | `packager.rs` (macOS `hdiutil`) | Build a `64 KiB` cluster-aligned single-file exFAT disk image on macOS for ShadowMount+. |
| **Prepare Folder** (`folder_prepare`) | Folder | `workshop.rs` | Unpack `.zip`/`.7z`/`.rar` archives, merge Base + Update folders, apply custom titles, and strip `.DS_Store` / `._*` files. |
| **`.zip` Archive** (`zip`) | `.zip` | `workshop.rs` | Pack a prepared or merged game folder into a portable Deflate-compressed `.zip` archive. |
| **Direct to PS5** (`direct_ps5_push`) | FTP Stream | `ftp.rs` | Stream an existing folder, `.pkg`, `.exfat`, `.ffpfsc`, or `.ffpkg` straight to the active PS5 storage drive without rebuilding locally. |

---

## 3. Merging Updates & Customizing PS5 Titles

- **Merge Update / Patch Folder**: Click **Browse** next to **Optional Update / Patch Folder to Merge** to overlay an update folder on top of the base folder in a temporary workspace before packaging.
- **Customize Name on PS5**: When `sce_sys/param.json` is present, check **Customize Name on PS5** and enter the display name you want written into `localizedParameters` / `titleName` before building.
- **exFAT Options**: When **`.exFAT Image`** is selected, you can customize the 11-character ASCII volume label and cluster size (`4`, `8`, `16`, `32`, `64` [recommended], or `128 KiB`).

---

## 4. Sequential Build Queue & Automatic PS5 Hand-Off

1. Set **After Build (Hand-off)** to one of:
   - **Keep in Staging only** — saves the built artifact in `~/PSPackForge` (or your configured staging folder).
   - **Upload to active PS5 storage** — automatically enqueues an FTP upload to your selected PS5 drive (`remotePkgDir` for `.pkg`/`fpkg`, `remoteHomebrewDir` for `.exfat`/`.ffpfs`/`.ffpfsc`/`.ffpkg`/folders).
   - **Upload & ShadowMount+ Install/Rescan** — uploads to PS5 and triggers ShadowMount+ install (for `.pkg`) or library rescan (`10101`).
2. Click **Add to Queue** to stack multiple games, reorder pending jobs with the Up/Down arrows, or click **Build Now** to start immediately.
3. Completed jobs display their output size, SHA-256 digest, **Reveal**, and **Push to PS5** actions.
