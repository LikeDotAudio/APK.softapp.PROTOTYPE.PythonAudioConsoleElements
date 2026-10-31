# archive/ — not part of the app

The launcher's **Console Elements** page is the Web Audio channel strip at the repository root (`index.html`,
`src/`, `dist/`). Nothing here is loaded by it, and nothing here is published: `display.json` declares
`"publish": ["index.html", "dist"]`, so the FTPS deploy ships only those two, and the root `.dockerignore`
already drops every `Softapps/**/*.py` from the image.

## `python-snapshot/` — the Python/Tkinter widget library, archived (2026-10-30 audit)

A read-only snapshot of `oaGuiElements` (widget library), `oaGuiEditorWYSIWYG` (JSON layout editor), `9_Zoo/`
(widget presentations) and `Elements.py` (the Tk showcase). It imports eight packages that exist nowhere in
`PODS/` — `oaGui`, `oaConfigurationManager`, `oaStyle`, `oaLogging`, `oaComBroker`, `oaComProtocols`,
`oaStateCache`, `loguru` — and runs only against the stand-in `mock_init.py`.

**One reader outside this repo:** NODE.BareMetal's `/api/frames/grabbag` (`build_grabbag`) lists the 43
`sample.json` widget presentations under `python-snapshot/oaGuiElements/`. They are data, not code, so the
archive move does not retire them; the grab-bag keeps reading them here. The Web Audio strip's two TypeScript
components (`src/components/Knob.ts`, `VUMeter.ts`) have no `sample.json` presentation and are not grab-bag
frames. Moving or renaming `python-snapshot/oaGuiElements/` needs that reader repointed in the same change.

It was moved here, not deleted, so it can come back: `git mv archive/python-snapshot/* .` reverses it, and
restoring the eight packages as a versioned dependency is the way to make it real again.

| Run | Command (from this repository's root) |
|---|---|
| Tests | `python3 -m pytest` — `python-snapshot/conftest.py` installs the stand-in before collection |
| Showcase | `cd archive/python-snapshot && python3 Elements.py` (needs `orjson` and a display) |
| A package entry | `cd archive/python-snapshot && python3 -m oaGuiElements.Entry` |

`conftest.py` is the one place the snapshot root is put on `sys.path`; scripts run from that folder get it
from Python itself.

The editor's **Test** button publishes `{"layout": <path relative to python-snapshot/>, "config": …}` on
`APK.audio/System/Control/UI/Rebuild` (`REBUILD_TOPIC` in `oaGuiEditorWYSIWYG/Managers/runner/mqtt_tester.py`)
through the tree's own bus adapter. **Nothing subscribes to that topic** today.
