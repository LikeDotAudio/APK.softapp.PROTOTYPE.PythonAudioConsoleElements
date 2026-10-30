# Delivery — PROTOTYPE.PythonAudioConsoleElements

## Build

- **Web strip**: `tsc -p .` (the monorepo root's TypeScript) writes `dist/`. `dist/` is committed, so nothing
  builds at deploy time — an edit to `src/` without a rebuild ships the old `dist/`.
- **Python**: nothing to build.

## Test

- `python3 -m pytest` → 97 passed, 3 skipped, 4 xfailed (2026-10-30).
- `tsc --noEmit -p .` → clean (2026-10-30).
- Monorepo smoke run: [SMOKE.md](../%F0%9F%A7%A9Manual%20and%20Artifacts/SMOKE.md).

## Ship

- **Repository**: `https://github.com/LikeDotAudio/APK.softapp.PROTOTYPE.PythonAudioConsoleElements` — a submodule at
  `PODS/POD.THIN/Softapps/MANAGEMENT_AND_UTILITIES/PROTOTYPE.PythonAudioConsoleElements`. No GitHub workflow.
- **Image**: `web-static` (`PODS/POD.THIN/WEB.Frontend-Assets/Docker/Dockerfile`) copies the Softapps tree; Storage-Portal
  (`:8080`) proxies `/APK:Softapps/` to it (PLAN-3421.01).
- **Where it lands**: `http://127.0.0.1:8080/APK:Softapps/MANAGEMENT_AND_UTILITIES/PROTOTYPE.PythonAudioConsoleElements/index.html`
  (200 on 2026-10-30).
- **The Python half never ships**: the root `.dockerignore` drops `PODS/POD.THIN/Softapps/**/*.py` (PLAN-3422.01) —
  `Elements.py` answers 404 on `:8080`. It runs only from a checkout.

## After an edit

`up-stack.sh WEB.Frontend-Assets` (after `tsc -p .` if `src/` changed). Push and pointer bump:
`.apk.scripts/deploy_all.py`.

## Not automated

- No CI runs pytest or `tsc`; nothing checks that `dist/` matches `src/`.
