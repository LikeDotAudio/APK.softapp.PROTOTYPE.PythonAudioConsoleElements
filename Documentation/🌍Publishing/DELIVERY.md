# Delivery — PROTOTYPE.PythonAudioConsoleElements

## Build

- **Web strip**: `npm run build` (`package.json` pins `typescript` 7.0.2; the binary resolves from the monorepo
  root's `node_modules`) writes ES-module `dist/`. `dist/` is committed, so nothing builds at deploy time —
  `npm run check:dist` fails when `src/` was edited without a rebuild.
- **Archived Python snapshot** (`archive/python-snapshot/`): nothing to build; not part of the app.

## Test

- `npm test` → builds, then `node --test test/*.test.mjs`: 4 pass (2026-10-30).
- `python3 -m pytest` (archived snapshot) → 106 passed, 2 skipped, 3 xfailed (2026-10-30).
- Monorepo smoke run: [SMOKE.md](../%F0%9F%A7%A9Manual%20and%20Artifacts/SMOKE.md).

## Ship

- **Repository**: `https://github.com/LikeDotAudio/APK.softapp.PROTOTYPE.PythonAudioConsoleElements` — a submodule at
  `PODS/POD.THIN/Softapps/MANAGEMENT_AND_UTILITIES/PROTOTYPE.PythonAudioConsoleElements`. No GitHub workflow.
- **Image**: `web-static` (`PODS/POD.THIN/WEB.Frontend-Assets/Docker/Dockerfile`) copies the Softapps tree; Storage-Portal
  (`:8080`) proxies `/APK:Softapps/` to it (PLAN-3421.01).
- **Where it lands**: `http://127.0.0.1:8080/APK:Softapps/MANAGEMENT_AND_UTILITIES/PROTOTYPE.PythonAudioConsoleElements/index.html`
  (200 on 2026-10-30).
- **Only the strip ships to the site**: `display.json` declares `"publish": ["index.html", "dist"]`, so the FTPS
  deploy (`.apk.scripts/deploy_excludes.py (root)` `declared_publish`) carries nothing else. The
  root `.dockerignore` drops `PODS/POD.THIN/Softapps/**/*.py` from the image (PLAN-3422.01); the archive's JSON
  zoo still rides in the image's Softapps copy, unaddressed.

## After an edit

`up-stack.sh WEB.Frontend-Assets` (after `npm run build` if `src/` changed). Push and pointer bump:
`.apk.scripts/deploy_all.py`.

## Not automated

- No CI (by the root's rule: checks run by hand before push). The one-command checks are `npm test`,
  `npm run check:dist` and `python3 -m pytest`.

## Delivered from the 2026-10-30 audit

Console Elements is a softapp tile in the OS launcher (`Utilities` › `Widgets`), served from the
`WEB.Frontend-Assets` image and the FTPS site.

- **Python snapshot archived, the strip is the product** — `oaGuiElements/`, `oaGuiEditorWYSIWYG/`, `9_Zoo/`, `Elements.py`, `mock_init.py`, `conftest.py` and the two root tests moved with `git mv` to `archive/python-snapshot/` (reversible; `archive/README.md` says how and why). `display.json` `"publish": ["index.html", "dist"]` keeps it off the site. Verified: `python3 -m pytest` from the repo root still collects it, 106 passed / 2 skipped / 3 xfailed.
- **Rebuild publisher through the bus adapter, named topic, no host path** — `mqtt_tester.py` drops its inline `paho` client for `oaComProtocols`' `publish_payload`, spells the topic once as `REBUILD_TOPIC`, and sends `layout` relative to the snapshot root instead of `json_filepath.resolve()`. No subscriber exists; documented in `archive/README.md` and ARCHITECTURE. Verified: `Tests/Managers/test_mqtt_tester.py` (3 tests).
- **Dead overlay tree removed** — `Interface/overlays/` (imported by nothing) and its commented-out `Tests/Tabs/layout_overlays/` deleted; `layout_engine/overlays/` is the one implementation. Verified: pytest green.
- **One `normalize_path`** — the two diverged copies merged into `oaGuiEditorWYSIWYG/Methods/path_resolver.py` with `any_root=` keeping each tab's behaviour (Element Properties: any root; Tree Refactor: `any_root=False`). Verified: `Tests/Core/test_path_resolver.py` (3 tests).
- **Source-less `*_rs` stubs and the nested CI.yml removed** — the eight `*_rs/` folders (bare `pyproject.toml`s, plus `oaMeteringEngine_rs/` with its never-run `.github/workflows/CI.yml` and a test that always skipped). Verified: pytest green (the skip count fell from 3 to 2).
- **Pinned toolchain and a test for the strip** — `package.json` pins `typescript` 7.0.2 with `build`, `test` and `check:dist`; `test/audioEngine.test.mjs` wires `AudioEngine` against a fake `AudioContext`. `"type": "module"` also fixes a live defect: `dist/` was CommonJS (`exports`/`require`) loaded by `<script type="module">`, so the page threw on load; it is now ES modules. The test also caught that changing waveform while playing did nothing (`startAudio()` returned early on `isPlaying`); `setWaveform` now stops first. Verified: `npm test`, 4 pass.
- **`sys.path` hacks** — removed from `Elements.py`, `oaGuiElements/Entry.py`, `oaGuiElements/Core/graphing/Entry.py` (which walked up for a non-existent `GEMINI.md` and so prepended `/`), the same walk in `oaGuiEditorWYSIWYG/Entry.py`, and three test files; `conftest.py` is the one place pytest sets the path. `run_builder.py`/`runner_env.py` keep theirs: they bootstrap a separate child process. Verified: pytest green.
- **Docs, manifest and leftovers agree** — README, ARCHITECTURE, PRINCIPLES, this page and the `conftest.py` header carry one count (eight packages) and the measured results; `display.json` drops the unused `topic` and describes the strip only; the two `.old` zoo files deleted.
- **WS-07 Meter amber is not the brand accent** (from the SDK/contracts audit) — `src/components/VUMeter.ts` drew its amber segments in `#f4902c`, the brand accent; it now uses `#d29922`, the `kinda` tone of `contracts/tokens/state.json`, with a comment saying so (a canvas fill cannot read the CSS token). `dist/` rebuilt. Verified: `npm test` (4 pass), `grep -rniF '#f4902c' src dist index.html` empty.
- **WS-02 `publish` in display.json** (from the SDK/contracts audit) — Kept by design: the key is read by `.apk.scripts/deploy_excludes.py (root)` `declared_publish()`, which narrows the apk.audio FTPS walk to the listed entries; it is what keeps `archive/` off the site.

## Delivered 2026-11-11 – 2026-11-12

From this repository's own commits (the commit message is the record):

- vendor: apk-contracts web bundle refreshed from contracts/generated/web (report.ts: LogLine + ProblemRecord, System/Problems family) (`5309582`)
- vendor/apk-softapp: re-vendored — every problem card is reported through the SDK (ROAD-3695 step 2) (`134ba90`)
- vendor: apk-contracts web bundle refreshed from contracts/generated/web (five report codes, ROAD-3695; unit-gate, ROAD-3684) (`5bc9a8f`)
- re-vendor apk-contracts web bundle: contracts 2.4.0 retires APK.audio/Tests/{suite} (ROAD-3729) (`c8ccb89`)
- wiki: lanes, README and smoke result refreshed (wiki.py + smoke.py) (`f8b1eaf`)
- docs(smoke): pass — results in the wiki (`51899ce`)
- vendor: apk-contracts re-vendored (contracts gained the youtube_audio problem codes, root f013ba68a) (`6e0dbea`)
- vendor/apk-contracts: refresh to contracts/generated/web after ROAD-3759 (contracts split; CHAT_TOPIC origin note) (`0389492`)
- vendor: apk-softapp / apk-table re-joined from their parts (one GENERATED banner line; ROAD-3762) (`8cc769d`)

## Releases
- **Released `2.0.0`, tag `v2.0.0`** (2026-11-01, ROAD-3452, the owner's V2) — no SDK pin; every manifest says 2.0.0; GitHub release `v2.0.0`.
