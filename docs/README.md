# PSPackForge Documentation Hub

Welcome to the modular documentation suite for **PSPackForge**. Each document covers a dedicated area of the desktop application so user workflows, safety guards, and technical details stay cleanly organized.

## Guides

| Guide | Topics Covered |
| :--- | :--- |
| [Catalog & Downloads](catalog-and-downloads.md) | BlackBox, Overdrive, Pegasus-DL & Jobee'sLair feed adapters, Games/Homebrew split, source deduplication, archive passwords, HTTP Range `.part` downloads, SHA-256 checks, and interactive WebView mirror capture |
| [Staging & Packaging](staging-and-packaging.md) | Local staging directory (`~/PSPackForge`), artifact classification, safe `.zip`/`.7z`/`.rar` extraction, `.001` part joining, macOS 64 KiB `.exfat` builder (`hdiutil` + `newfs_exfat`), and console push workflow |
| [Workshop & Format Conversion How-To](workshop-guide.md) | Step-by-step guide for Workshop source inspection, fake `.pkg` (`fpkg`), `.ffpfsc`/`.ffpfs`, UFS2 `.ffpkg`, `.exfat`, update merging, custom titles, and sequential build queue |
| [PS5 Console & Storage](ps5-console-and-storage.md) | Multi-PS5 console profiles, FTP connection diagnostics, Internal SSD / M.2 SSD / USB Extended / USB drive detection, mount safety guards, streaming upload queue, ShadowMount+ HTTP/JSON API, PSPF Helper & Stream & Install, and PS5 Payload Manager / `elfldr` control |
| [PS5 File Manager](file-manager.md) | Full remote CRUD, Create New File templates, Image Viewer, File Editor, protected-path guards, and real Game Title resolution |
| [Architecture & Development](architecture-and-development.md) | Tech stack, directory structure, Tauri IPC command & event reference, settings persistence, test suites, and GitHub Actions CI/CD |
| [Changelog](changelog.md) | Chronological log of releases and implemented capabilities |
| [Roadmap](roadmap.md) | Planned features and milestones for `v0.2.0` and beyond |

## Documentation Maintenance Policy

See [the root README](../README.md) for contributor guidelines. Whenever significant features, UI workflows, settings, or backend commands change, the matching guide in `docs/`, [README.md](../README.md), and [changelog.md](changelog.md) must be updated together so documentation always matches actual code behavior.
