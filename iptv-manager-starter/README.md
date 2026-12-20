# IPTV Manager starter

This is a conservative starter for a private GitHub repository.

## Files
- `.github/workflows/update-iptv.yml`: daily + manual workflow.
- `sources/approved.m3u`: manually curated input playlist.
- `scripts/build_playlist.py`: parser, exact-name filtering, HTTPS-only output, URL deduplication.
- `output/television.m3u`: generated output.

## Install
1. Keep the GitHub repository **Private**.
2. Upload these files while preserving their folder paths.
3. Run **Actions → IPTV Manager - Validate and Build → Run workflow**.
4. The generated list will appear at `output/television.m3u`.

## Important
- The workflow does not download arbitrary community playlists. A free-to-view stream is not automatically licensed for redistribution or playlist reuse.
- Add a channel to `sources/approved.m3u` only after checking the broadcaster's official source and terms.
- The TRT Belgesel `-dai` URL is a candidate found in a public community playlist, not a confirmed official endpoint. The build does not test playback.
- `kurdi.m3u` is an optional legacy input. Review it for rights and remove it from `SOURCE_FILES` in the Python script if you do not want it merged.
- HTTPS is required in generated output. Non-HTTPS streams are reported and skipped, not silently accepted.
- The script does not proxy, rehost, bypass geo-blocking, or remove DRM.
- GitHub scheduled workflows use UTC. This starter runs at 02:00 UTC; adjust the cron if desired.
