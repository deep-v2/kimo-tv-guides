# kimo-tv-guides

TV listings (now / next) for the TV app in Kimo OS.

A GitHub Actions job runs twice a day: it picks the channels the TV app can play for each country in
`countries.txt` (from the [iptv-org API](https://github.com/iptv-org/api)), grabs two days of listings with
[iptv-org/epg](https://github.com/iptv-org/epg), and saves `guides/<COUNTRY>.json`.

The TV reads `https://raw.githubusercontent.com/deep-v2/kimo-tv-guides/main/guides/<COUNTRY>.json`.

- Add a country: put its two-letter code (as iptv-org writes it, e.g. `AR`, `UY`, `UK`) on a new line in `countries.txt`.
- Run it now: Actions › TV guides › Run workflow.
- Only channels that a guide website covers get listings (for Argentina about a quarter of them).

Format: `{"t": generated, "ch": {"Telefe.ar": [[start, stop, "title", "category"], ...]}}`, times in unix seconds (UTC).
