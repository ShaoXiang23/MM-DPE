# MM-DPE private project page

The project page includes the method overview, quantitative results, and a full-recording viewer for the three examples. [GitHub project overview](../README.md)

The page is available as a private local preview.

From the repository root:

```bash
node project-page/preview.mjs 8768
```

The server uses this computer’s loopback address to load media and timelines. [Open the local preview](http://127.0.0.1:8768/)

## Real examples

| Action | Recording | Verified core | Primary → MM-DPE |
|---|---|---|---|
| [Keep](assets/v2/keep-local.gif) | MSDWild 01137 | 65.402–66.791 s | S2 + S3 → S2 + S3 |
| [Add](assets/v2/add-local.gif) | MSDWild 02731 | 81.704–83.299 s | none → S3 |
| [Remove](assets/v2/remove-local.gif) | MSDWild 02036 | 34.093–34.680 s | S1 + S2 → S1 |

Each case includes a local detail GIF, a roughly ten-second full-frame GIF,
audio-enabled MP4 equivalents, and the complete selected SD_demo recording.
Predictions and source footage are unchanged. Operations are final RTTM set
differences, not internal network action logs. Reference data is only for
post-hoc selection, display alignment and verification. Context may contain
errors; Keep is retention, not error reduction. No new inference or scoring.

## Assets and download size

Six GIFs total 19,941,433 bytes. Nine MP4s total 49,720,082 bytes, including
three full recordings.
The downloadable example ZIP is assembled in the browser from existing files
only when requested, saving a duplicate 24.4 MB archive in Git. No data is sent
back to a server. Individual GIF/MP4 downloads remain available.

Figure 2 colors are retained: theme #8463C6, Keep #A56BB7, Add #229C73,
Remove #FF0000. Small text uses darker companion colors for readability.

The selected real footage and reference display metadata are private research
demonstration material, subject to the original dataset/media terms. The root
MIT code license does not relicense that material. This is not a dataset or
checkpoint distribution. See assets/v2/manifest.json for provenance and
ASSET_MANIFEST.json for the explicit allowed file list and hashes.

## Large-media storage

Six large assets are stored as binary pieces under `media-parts/`. The preview verifies their SHA256 hashes and restores the original GIFs and MP4s before serving the page. The three close-up GIFs are tracked directly so GitHub can display them in the main README.
