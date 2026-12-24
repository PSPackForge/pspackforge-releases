# Catalog & Downloads

PSPackForge combines multi-source catalog browsing (games and homebrew) with a resumable multi-stream download manager and interactive browser-capture handoff.

---

## 1. Multi-Source Package Catalog

Catalog state and UI are implemented across `src/catalog/adapter.ts`, `src/catalog/overdrive.ts`, `src/catalog/pegasus.ts`, `src/catalog/jobees.ts`, `src/catalog/schema.ts`, `src-tauri/src/catalog_fetch.rs`, `src/components/StoreView.tsx`, `src/components/GameCard.tsx`, and `src/components/GameDetailModal.tsx`.

### Supported Catalog Feeds

| Feed | Default Source | Source Format | Caching Strategy |
| :--- | :--- | :--- | :--- |
| **BlackBox** (`BB`) | `https://raw.githubusercontent.com/D3ATHLY/blackbox/main/catalog` | `revision.json` + `catalogue-v2.json` | Revision check + local cache in app data dir |
| **Overdrive** (`OD`) | `https://raw.githubusercontent.com/MyLuxy/overdrive/main/app/data` | `catalog.js`, `formats.js`, lazy per-title `releases/{TITLE_ID}.json` & `pages/{TITLE_ID}.json` | HTTP `ETag` / `304 Not Modified` caching |
| **Pegasus-DL** (`PG`) | 7 community JSON feeds (`dlps`, `pippo-exfat`, `pfs`, `evox-coreos`, `zer0`, `padrino`, `ps4-collection`) | Pegasus-DL JSON (`games` / `items` / `packages` arrays) via `fetch_pegasus_catalog` | HTTP `ETag` / `304 Not Modified` + local JSON cache |
| **Jobee'sLair Homebrew** (`JL`) | `https://raw.githubusercontent.com/JVK3R/JobeesLair/main/app/data/homebrew.json` | Open-source PS5 homebrew JSON (300+ apps, emulators, ports & payloads) via `fetch_pegasus_catalog` (`source_id = "jobees-homebrew"`) | HTTP `ETag` / `304 Not Modified` + local JSON cache |

- **Zod Schema Validation**: Incoming records across all feeds are parsed and validated with Zod before reaching UI components (`JobeesHomebrewSchema`, Pegasus schema, and BlackBox/Overdrive schemas).
- **Safe Overdrive Literal Parsing (`src/catalog/overdrive.ts`)**: Converts JavaScript object literals from `catalog.js` and `formats.js` into strict JSON via string sanitization (turning `\xHH` escapes into `\u00HH`, stripping unquoted import identifiers, and removing trailing commas) without using `eval`.
- **Format & Provider Normalization**: Normalizes release formats (for example mapping Overdrive's `ffpfs` format key to `ffpfsc`) and rewrites legacy Vikingfile mirror domains (`vikingf1le.*`, `vik1ngfile.*`, etc.) to `https://vikingfile.com`.
- **Overdrive Regional `twins` & Archive Passwords**: Extracts Overdrive's regional `twins` map into `snapshot.titleAliases` (used both for store discovery and PS5 File Manager badge resolution) and surfaces copyable `archivePassword` badges inside `GameDetailModal`.
- **Duplicate Feed Avoidance**: Jobee'sLair's main game catalog (`catalog.js` / `formats.js`) is intentionally excluded because it mirrors Overdrive, and `deduplicatePegasusSources` removes duplicate Pegasus-DL feed URLs before fetching.

### Merged View, Games/Homebrew Split & Filtering

- **Source Switcher & Badges**: Toggle seamlessly between `All`, `BlackBox` (`BB`), `Overdrive` (`OD`), `Pegasus-DL` (`PG`), and `Jobee'sLair Homebrew` (`JL`) in `StoreView`. Merged entries display combined badges (such as `BB+OD+PG`) with `titleId` and mirror-URL deduplication handled by `mergeCatalogSnapshots`.
- **Games vs. Homebrew Separation**: `isHomebrewCatalogItem` (`src/catalog/adapter.ts`) classifies homebrew apps, emulators, ports, and payloads (including `evoX-CoreOS` and `Jobee'sLair Homebrew`), powering the `All / Games / Homebrew` filter pills in `StoreView` and `HB` badges on `GameCard`.
- **Filtering & Sorting**: Filter by platform (`all`, `ps5`, `ps4`), release format, provider, or genre, search by title/Title ID/publisher, and sort by featured order, newly added, or alphabetical.
- **Lazy Overdrive Detail Loading**: Selecting an Overdrive title in `GameDetailModal` invokes `fetch_overdrive_title_detail` to retrieve per-title releases and optional game description text on demand.
- **Settings Controls**: Each feed family (`enableBlackboxCatalog`, `enableOverdriveCatalog`, `enablePegasusCatalogs` + per-source toggles in `pegasusSources`, and `enableJobeesHomebrew` / `jobeesHomebrewUrl`) can be independently enabled/disabled or customized in **Settings**.

---

## 2. Resumable Download Manager

Downloads are managed in `src-tauri/src/downloads.rs` and surfaced in `src/components/DownloadsView.tsx`.

- **HTTP `Range` `.part` Resume**: Downloads stream into `<stagingDir>/<filename>.part`. Pausing or restarting resumes cleanly from existing `.part` byte offsets when the server supports HTTP `Range` requests, before atomically renaming to the final file on completion.
- **Concurrency & Queue Persistence**: `DownloadManager` uses a Tokio semaphore initialized from `maxConcurrentDownloads` (default `2`) and persists tasks to `downloads.json` inside the app data directory. In-flight downloads (`downloading`, `queued`, `verifying`) automatically transition to `paused` on app relaunch.
- **Task Controls & Telemetry**: Supports **Enqueue**, **Pause**, **Resume**, **Cancel**, **Remove**, real-time speed & ETA updates over the `download:progress` Tauri event, and optional local **SHA-256 verification** (`verify_local_sha256`).
- **Custom Direct URLs**: `DownloadsView` includes a direct URL form allowing users to queue arbitrary HTTP/HTTPS packages directly into the staging folder.
- **Auto-Upload to PS5**: When `autoUploadToPs5` is enabled globally (or toggled per download), completed downloads are handed straight to `FtpManager` targeting the currently selected PS5 storage location (`remotePkgDir` for `.pkg`, `remoteHomebrewDir` for `.exfat`, `.ffpfsc`, or folders).

---

## 3. Interactive WebView Capture

For file hosts requiring interactive verification in a browser session (`requiresBrowser: true`), `src-tauri/src/browser_capture.rs` provides `open_provider_browser`:

- Opens a visible Tauri WebView window pointed at the normalized provider URL.
- Listens for final storage URLs (such as R2, S3, B2, GCS, CDN storage hosts, signed `x-amz-signature=` URLs, `response-content-disposition=attachment`, or direct `.pkg`/`.exfat`/`.ffpfsc`/archive paths) and Tauri download initiation events.
- Emits `browser:download-resolved` with the resolved direct URL and suggested filename back to the main window (`useAppStore.ts`), closes the helper window, and queues the transfer in `DownloadManager`.

### Optional Account Connectors (10 Supported Mirror Providers)
- **Supported Providers**: `Archive.org`, `Vikingfile`, `AkiraBox`, `Datanodes`, `1Fichier`, `MediaFire`, `Gofile`, `Pixeldrain`, `MEGA`, and `Filekeeper`.
- **Why**: Some Archive.org mirrors require an authenticated session and return `HTTP 403` to unauthenticated requests, while other mirror hosts persist session state or premium tokens across **Verify & Download**.
- **How it works**: In **Settings → Account Connectors** (or directly from a mirror card in `GameDetailModal.tsx` via `resolveConnectorForMirror`), users can optionally sign in via a native Tauri WebView (`open_connector_login` in `src-tauri/src/connectors.rs`). Because **Gofile** uses email magic links and auto-mints guest tokens in-page, connecting **Gofile** opens `GofileTokenModal.tsx` where you can either click **Use Guest Account** (`connect_gofile_guest`), paste a paid Account Token or Magic Link URL (`save_gofile_token`), or click **Clear Cookie** to switch accounts.
- **Session Storage & Redirects**: Only session cookies (never raw passwords) are saved locally in `connectors.json` (`0600` permissions on Unix). `DownloadManager` (`send_with_connector_redirects` in `src-tauri/src/downloads.rs`) attaches the provider's `Cookie` header across same-provider redirects (e.g., `archive.org` → `*.archive.org`) and never forwards cookies to unrelated third-party hosts. Users can disconnect anytime with `disconnect_connector`.

---

## 4. Mirror Reliability, Local Flagging & Sanitized Reporting

Mirror reliability controls are implemented across `src/types/mirrors.ts`, `src/utils/mirrorFlags.ts`, `src/components/GameDetailModal.tsx`, `src/components/SettingsView.tsx`, `src-tauri/src/config.rs`, and `src-tauri/src/catalog_fetch.rs`.

- **Reliability Sorting & External-Host Labeling**: `sortMirrorsByReliability` orders mirrors in `GameDetailModal` from working direct mirrors → browser-verified external hosts (clearly labeled `External host · opens browser verification (may show third-party ads)`) → sign-in required → detected unavailable (`HTTP 403`/`404`) → community advisory → locally flagged. Unavailable, advisory-matched, and flagged mirrors are visually dimmed and use `Download Anyway` / `Verify Anyway` so manual override remains available.
- **Per-Mirror Local Flagging (`flagged_mirrors.json`)**: Every mirror row includes a **Flag** button opening an inline drawer with four reason tags (`Dead / removed`, `Ad redirect / fake buttons`, `Wrong or fake file`, `Login / region blocked`) and an optional note. Flags persist locally in `flagged_mirrors.json` (keyed by normalized URL with credentials, `#` fragments, and ephemeral `token`/`sig`/`x-amz-*`/`utm_*` params stripped).
- **Hide & Manage Flagged Mirrors**: **Settings → Catalogs → Mirror Reliability & Flagged Links** lets users toggle **Hide locally flagged mirrors in game details** (`hideFlaggedMirrors`), unflag individual entries, or clear all local flags. When hidden, `GameDetailModal` shows a quick **Show** toggle in the mirrors header.
- **Opt-In Sanitized Reporting (Zero Telemetry)**: PSPackForge never sends background reports. From the inline flag drawer, users can optionally click **Flag & Report on GitHub** (opens a pre-filled `dead-link.yml` issue on `PSPackForge/pspackforge-releases`), **Email Report** (`support@pspackforge.com`), or **Copy Report**—each stripping credentials, tokens, cookies, and LAN IP addresses.
- **Read-Only Community Advisories (`mirror-advisories.json`)**: During catalog sync (or manually in Settings), `fetch_mirror_advisories` fetches `https://raw.githubusercontent.com/PSPackForge/pspackforge-releases/main/data/mirror-advisories.json` using HTTP `ETag` caching (`enableMirrorAdvisories`, `mirrorAdvisoriesUrl`). On `PSPackForge/pspackforge-releases`, `sync-mirror-advisories.yml` runs on issue events and hourly (`0 * * * *`) using a 3-tier confirmation pipeline:
  1. **Automated direct-host probes** (`archive.org`, `github.com`, `pixeldrain.com`, `vikingfile.com`) apply `verified-dead` on `HTTP 404`/`410` (never on `403` login gates) and re-check hourly for recovery.
  2. **Anti-Sybil community quorum & automatic deduplication** counts unique GitHub issue authors and 👍 (`+1`) reactions from accounts `>= 30` days old (`3+` warn, `5+` auto-hide; `verified-dead` + `2+` auto-hide). `mirror-advisories.json` also publishes an `openIssues` lookup so `GameDetailModal` redirects users to **Flag & Confirm (+1) Existing Issue** when an issue already exists, and the workflow automatically merges & closes any same-hour duplicate issues while preserving the reporter's confirmation count.
  3. **Maintainer labels** (`confirmed`, `hide-mirror`, `false-positive`, `keep-active`) override thresholds immediately. When `autoHideConfirmedMirrors` is enabled (default), `action: "hide"` mirrors are hidden by default and can still be revealed per title.
