# Cairo Metro Guide 🚇

Find the route between two places in Cairo: nearest station, stations in order, transfers,
ticket price, estimated time, and how to get to / from the station (walk, microbus, taxi, apps).
Arabic and English.

**Algorithms (Python):** BFS (fewest stations) · Dijkstra (fastest, with a transfer penalty) ·
nearest station (haversine distance).

## How it works
The website is static (HTML + JS). The Python files run **inside the browser** with
[Pyodide](https://pyodide.org), so the algorithms are real Python and no server is needed.

| File | What it does |
|---|---|
| `index.html` | The website (design, map, language switch) |
| `metro_data.py` | Stations, lines, areas, Arabic names, prices and settings |
| `metro_algorithms.py` | BFS, Dijkstra, ticket price, time, nearest station, transport estimates |
| `api.py` | Small functions the website calls |
| `py_bundle.js` | **Generated** copy of the Python files for the browser |
| `build_bundle.py` | Regenerates `py_bundle.js` |

## Run it
Double-click `index.html` (internet is needed the first time to download Pyodide, a few seconds).

Test the algorithms alone, no browser: `python metro_algorithms.py`

## After editing a Python file
```
python build_bundle.py
```
then refresh the page.

## Publish on GitHub Pages (free link)
1. Create a new **public** repo on github.com (for example `cairo-metro-guide`).
2. Upload all the files in this folder (drag and drop, or `git push`).
3. Repo → **Settings → Pages** → Source: **Deploy from a branch** → Branch: `main` / `(root)` → Save.
4. After a minute the site is live at `https://<your-username>.github.io/<repo-name>/`.

### Custom domain (optional)
Settings → Pages → **Custom domain** → type your domain → Save.
Then at your domain provider add DNS records (see GitHub docs: "Managing a custom domain for your GitHub Pages site").
Tick **Enforce HTTPS** when it becomes available.

## Notes
- Station and area coordinates are approximate.
- Metro ticket tiers: 10 / 12 / 15 / 20 EGP (fares since 27 March 2026).
- White taxi: 15 EGP start (includes 1st km) + 4 EGP/km (Cairo tariff, March 2026).
  Microbus and app prices are estimates only.

## New in this version
- Share button: the route is stored in the link (`#by=..&from=..&to=..`), so a WhatsApp link opens the same route.
- Works offline after the first visit (`sw.js` caches the site and Python). Installable on a phone (`manifest.webmanifest`).
- Link preview tags (title/description) and a fare disclaimer.
Note: keep sw.js, manifest.webmanifest and icon.svg next to index.html when uploading. If you change files later, raise `CACHE` in sw.js (metro-v2).
