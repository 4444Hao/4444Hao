# Matrix Neofetch v2.0 / v2.1

This is a GitHub Profile README, not a GitHub Pages site. The repository must be public and named exactly `4444Hao` under the same account. The default branch is `main`.

## Local setup (PowerShell)

```powershell
python -m pip install -r requirements.txt
python scripts/generate.py
Invoke-Item .\assets\terminal-dark.png
Invoke-Item .\assets\terminal-light.png
```

`config.json` controls the displayed sections, rows, order, theme colors, crop, ASCII density and footer. Remove a row to hide it; set a section's `enabled` to `false` to hide the whole section. Do not add sensitive details to this public repository. The source avatar is `assets/avatar-original.png`. The v1.0 artwork is retained. `scripts/generate_v1.py` is the archived v1 generator.

The two ASCII text files share identical geometry; theme colors live in the SVG. PNGs are local previews (not committed). SVG uses actual text and standard monospace fallbacks. GitHub's actual font rendering and theme selection may differ from the PNG preview. `<picture>` follows the viewer's `prefers-color-scheme` where supported, which may differ from a manual GitHub theme setting.

## Data

```powershell
python scripts/generate.py --fetch
```

REST requests get public repo count, followers, and creation date. Without a token, contribution counts remain unavailable or retain the cache. GraphQL sums API-visible contribution calendars for each UTC calendar year from the account creation year; the current-year metric is labeled with the cached year. Values may differ from the GitHub profile, particularly for private contributions and time zones. `--` means unavailable, not zero. If a request fails, its prior valid values remain; no refresh timestamp is included, and contributions update as a group only after every annual query succeeds.

The daily workflow uses GitHub's built-in token by default. If GraphQL is denied, public REST metrics still update; optionally add a least-privilege token appropriate for querying the account's contributions as the Actions secret `PROFILE_STATS_TOKEN` (Settings > Secrets and variables > Actions). Never commit a token. Private contributions are not guaranteed. No token is needed to render locally.

## Deploy

Review the files, then commit and push to `main` (no force push). The scheduled workflow runs at 00:00 UTC (08:00 UTC+8), subject to GitHub scheduling delays; manually trigger it under Actions > Update Matrix profile > Run workflow. Repository Actions must allow the job's `contents: write` permission, and branch rules must allow its push. If a concurrent manual push causes a non-fast-forward rejection, rerun the workflow after the other push completes. No PR event has write permissions. `git pull --ff-only` before editing after automated updates.

The older static artwork remains in `assets/`; the profile README now references the two SVGs. To restore v1, use Git history. No third-party stats image service is required.
