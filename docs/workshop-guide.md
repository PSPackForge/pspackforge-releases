# Workshop How-To

The **Workshop** tab lets you inspect decrypted game folders, archives, `.pkg` files, and disk images, merge update folders, customize a game's display title on PS5, convert between formats, and queue batch builds straight to your console.

You can also browse this guide inside the app under **Help & How-To**.

---

## 1. Loading a Source

1. Open **Workshop** in the sidebar (or click **Workshop** on any item in **Staging**).
2. Load an input using any of three methods:
   - **Drag & Drop** a folder, `.zip`, `.pkg`, `.exfat`, `.ffpkg`, `.ffpfs`, or `.ffpfsc` file into the drop zone.
   - Click **Select Folder** or **Select File**.
   - Click any chip under **Quick-load from Staging**.
3. Workshop inspects the source automatically:
   - **PS5 Folders**: Displays title name, Title ID, Content ID, version, icon preview (`icon0.png`), `eboot.bin` status, and compressed asset counts.
   - **PS4 Folders**: Reads title name, Title ID, version, and icon preview.
   - **`.pkg` & Split-`.pkg` Sets**: Reads package Content ID, Title ID, entry count, and numbered split parts (`*_0.pkg`, `*_1.pkg`, ...).
   - **`.ffpfs` / `.ffpfsc` / `.ffpkg`**: Validates container headers and displays size and block metadata.

---

## 2. Choosing a Target Format

| Target | Output | Best For |
| :--- | :--- | :--- |
| **Fake `.pkg`** | `.pkg` | Standard installable PS5/PS4 package format embedding metadata, `icon0.png`, and payload filesystem |
| **`.ffpfsc` Image** | `.ffpfsc` | Compressed `64 KiB` block PFS container for smaller footprints on external storage |
| **`.ffpfs` Image** | `.ffpfs` | Uncompressed `64 KiB` block PFS container with zero decompression overhead |
| **`.ffpkg` (UFS2)** | `.ffpkg` | UFS2 filesystem game container from a decrypted folder |
| **`.exFAT` Image** *(macOS)* | `.exfat` | `64 KiB` cluster-aligned single-file exFAT image for ShadowMount+ |
| **Prepare Folder** | Folder | Unpack `.zip`, merge Base + Update folders, apply custom title, and strip `.DS_Store` / `._*` files |
| **`.zip` Archive** | `.zip` | Pack a prepared or merged game folder into a portable `.zip` archive |
| **Direct to PS5** | FTP Transfer | Stream an existing folder, `.pkg`, `.exfat`, `.ffpfsc`, or `.ffpkg` straight to your active PS5 drive |

---

## 3. Merging Updates & Customizing Titles

- **Merge Update / Patch Folder**: Browse to an optional update/patch folder to overlay its files onto the base game folder before building.
- **Customize Name on PS5**: For PS5 titles with `sce_sys/param.json`, enable **Customize Name on PS5** and type the exact title you want shown on the PS5 home screen.
- **exFAT Options**: When **`.exFAT Image`** is selected on macOS, customize the 11-character ASCII volume label and cluster size (`4`, `8`, `16`, `32`, `64` [recommended], or `128 KiB`).

---

## 4. Sequential Build Queue & PS5 Hand-Off

1. Choose an **After Build (Hand-off)** mode:
   - **Keep in Staging only** — saves finished builds in your Staging folder.
   - **Upload to active PS5 storage** — automatically uploads finished builds to your selected PS5 drive.
   - **Upload & ShadowMount+ Install/Rescan** — uploads to PS5 and triggers ShadowMount+ install (for `.pkg`) or library rescan (`10101`).
2. Click **Add to Queue** to line up multiple titles, reorder pending jobs with the arrow buttons, or click **Build Now** to start immediately.
3. Completed jobs display output size, SHA-256 checksum, **Reveal**, and **Push to PS5** buttons.
