# Catalog & Downloads

PSPackForge unifies community PS5 and PS4 game catalogs alongside open-source PS5 homebrew into one searchable library with resumable downloads and optional mirror sign-in connectors.

---

## 1. Multi-Source Package Catalog

### Included Catalog Feeds

| Feed | Badge | Coverage |
| :--- | :--- | :--- |
| **BlackBox** | `BB` | Curated PS5/PS4 package & image catalog |
| **Overdrive** | `OD` | PS5/PS4 game catalog, regional twin titles, and `64 KiB` exFAT releases |
| **Pegasus-DL** | `PG` | Community aggregators (`DLPS`, `Pippo .exFAT`, `PFS`, `evoX-CoreOS`, `ZER0GAME`, `Padrino`) |
| **Jobee'sLair Homebrew** | `JL` | `300+` open-source PS5 homebrew apps, emulators, ports, and payloads |

- **Games vs. Homebrew Separation**: Use the **All / Games / Homebrew** pills at the top of **Catalog** to view commercial game backups separately from homebrew apps (marked with `HB` badges).
- **Merged Sources & Deduplication**: Matching Title IDs and duplicate mirrors across enabled feeds are combined cleanly on one card with combined source badges (e.g., `BB+OD+PG`).
- **Filtering & Search**: Search by game name, Title ID (`PPSA*` / `CUSA*`), or publisher, and filter by platform (**PS5** / **PS4**), format, provider, or genre.
- **Archive Passwords & Regional Twins**: When a release requires a password to unpack, its card modal displays a one-click copyable password pill.
- **Customizing Feeds**: Open **Settings** to enable or disable any catalog feed family, toggle individual Pegasus-DL sub-feeds, or enter custom feed URLs.

---

## 2. Resumable Download Manager

- **Pause & Resume (`.part` files)**: Downloads stream directly into your staging folder (`~/PSPackForge` by default) as `.part` files. Pausing or relaunching the app preserves progress and resumes cleanly when the mirror supports HTTP byte ranges.
- **Live Concurrency Control**: Set how many simultaneous downloads can run in **Settings** (`Max Concurrent Downloads`). Lowering or raising the limit takes effect immediately for queued transfers.
- **Custom Direct URLs**: Paste any direct `http://` or `https://` package link into **Downloads** to queue it alongside catalog downloads.
- **SHA-256 Verification**: Verify downloaded artifacts against expected checksums directly in the download card.
- **Auto-Extract & Auto-Upload**:
  - Enable **Auto-Extract Archives** in **Settings** to automatically unpack `.zip`, `.7z`, and `.rar` files once downloaded.
  - Enable **Auto-Upload to PS5** (globally or per download) to send finished files straight to your active PS5 storage drive.

---

## 3. Browser Verification Capture

Some file hosts require a quick browser check before issuing a temporary download link. When you click a browser-verified mirror:

1. PSPackForge opens a built-in browser window at the mirror page.
2. Complete any prompt on the page and click the host's download link.
3. Once the final file URL resolves, PSPackForge automatically hands the download to the **Downloads** queue and closes the helper window.

---

## 4. Optional Account Connectors (`Archive.org` & `Vikingfile`)

- **Why they exist**: Certain Archive.org mirrors return `HTTP 403` to unauthenticated download requests, and Vikingfile can share active session state across transfers.
- **How to connect**: Open **Settings → Account Connectors** (or click **Sign In** directly on a mirror card) to log in through a native browser window.
- **Privacy & Security**: PSPackForge never stores or reads your raw password—only the active session cookie is saved locally on your computer and sent strictly to that provider's own domains during downloads. You can click **Disconnect** anytime to clear stored session cookies.
