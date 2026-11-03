# MM-DPE private project page

This folder is the v3 academic project page, colocated with the inference code.
The repository is private. GitHub Pages and public deployments are not enabled.

From the repository root:

```bash
node project-page/preview.mjs 8768
```

Open http://127.0.0.1:8768/ . The server binds only to this computer.
The page needs HTTP for local JSON and media loading. No package installation,
external font, analytics, model execution or authentication token is required.

## Real examples

| Action | Recording | Verified core | Primary → MM-DPE |
|---|---|---|---|
| Keep | MSDWild 01137 | 65.402–66.791 s | S2 + S3 → S2 + S3 |
| Add | MSDWild 02731 | 81.704–83.299 s | none → S3 |
| Remove | MSDWild 02036 | 34.093–34.680 s | S1 + S2 → S1 |

Each case includes a local detail GIF, a roughly ten-second full-frame GIF,
audio-enabled MP4 equivalents, and the complete selected SD_demo recording.
Predictions and source footage are unchanged. Operations are final RTTM set
differences, not internal network action logs. Reference data is only for
post-hoc selection, display alignment and verification. Context may contain
errors; Keep is retention, not error reduction. No new inference or scoring.

## Assets and download size

Six GIFs total 19,941,433 bytes. Nine MP4s total 49,720,082 bytes, including
three full recordings. The complete folder is approximately 71.4 MB.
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

Before a public release, review media permissions, paper/citation links and
publication metadata. A private repository alone does not make a Pages site
private; keep Pages disabled for this draft.

## Large-media storage

The GitHub connector has a practical large-request limit. Six large assets are
stored as lossless binary pieces under media-parts/, without base64 expansion
in Git. preview.mjs automatically verifies SHA256 and restores the original
GIF/MP4 bytes before serving the page. It needs no network and no extra package.
The restored files are ignored by Git; smaller media stay as ordinary files.

Before later static hosting, run `node project-page/prepare-media.mjs` and use
the restored assets together with the page files. Do not publish the source
folder without restoring media first. Pages remains disabled in this draft.
