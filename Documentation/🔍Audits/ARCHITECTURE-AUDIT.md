# 🔍 Architecture audit — PROTOTYPE.PythonAudioConsoleElements (2026-10-30)

Audited against the APK.audio multi-repo architecture standard: coupling, boundaries, duplication, contracts.
← [Audits](INDEX.md) · Improvements: [🛣Roadmap/IMPROVEMENTS.md](../%F0%9F%9B%A3Roadmap/IMPROVEMENTS.md)

## Bounded context
Two unrelated things in one repository: (a) a self-contained TypeScript / Web Audio channel strip (`index.html`, `src/`, committed `dist/`) that the launcher opens, and (b) a read-only snapshot of the Python/Tkinter widget library `oaGuiElements`, its JSON layout editor `oaGuiEditorWYSIWYG` and the `9_Zoo/` widget presentations. 843 tracked files, 682 of them Python.

**Sampled:** `README.md`, `display.json`, `index.html`, `tsconfig.json`, `src/` (file list), `conftest.py`, `mock_init.py` (shapes), `Elements.py`, `oaGuiEditorWYSIWYG/Managers/runner/mqtt_tester.py`, both `path_resolver.py`, both overlay trees, the breakoff managers, the `*_rs` folders, the import graph of `oaGuiElements` + `oaGuiEditorWYSIWYG` (grep of `from oa*`), one disabled test. Ran `python3 -m pytest` (100 passed, 3 skipped, 3 xfailed). The 539 widget files under `oaGuiElements/Core/` were counted by family, not read one by one.

## Context map
| Talks to | How (topic / endpoint / file / import) | Relationship |
|---|---|---|
| OS launcher (`WEB.OsApi` `walk_project()`) | `display.json` (`id` `ConsoleElements`, `app` path, `publish`) | Conformist |
| Monorepo root toolchain | `typescript` pinned in `package.json`, binary from the root `node_modules` | Declared dependency |
| (archived) `oaGui` and seven siblings | bare imports in `archive/python-snapshot/`, satisfied only by `mock_init.py` | Archived, outside the app |

## Scorecard
| Category | Score (0–3) | Finding |
|---|---|---|
| Coupling & Cohesion | 3 | The app is the self-contained strip; the Python snapshot is archived outside it, and pytest sets its path in one place. |
| Boundary Integrity | 3 | The strip touches no bus or network. The archived editor publishes through the tree's own adapter with a named topic and a relative id. |
| Duplication Control | 3 | One `normalize_path`, one overlay implementation, no stubs or `.old` files. |
| Testing & Contracts | 2 | `npm test` covers the strip's graph; the archived tree still tests only against `mock_init.py` shapes (inherent to an archive). |
| Change management | 3 | `package.json` pins the toolchain; `check:dist` catches a stale build; docs agree with the measured results. |
Score key: 3 meets the standard · 2 minor gaps · 1 significant gaps · 0 absent / violated.

## Findings
1. **Good: the web strip is self-contained.** `index.html` loads only `dist/app.js`, built from `src/*.ts` (`tsconfig.json`, `rootDir ./src`). It uses no network, no bus and nothing from a sibling repo. `src/audioEngine.ts` owns the Web Audio graph and the components only draw, which is a clean split.
2. **Good: the test suite is honest about what it cannot prove.** `archive/python-snapshot/conftest.py` marks the three failures that need the real `oaGui` as `strict` xfail, so a fix turns the run red.

Every other finding of this audit was delivered — see [🌍Publishing/DELIVERY.md](../%F0%9F%8C%8DPublishing/DELIVERY.md#delivered-from-the-2026-10-30-audit).
