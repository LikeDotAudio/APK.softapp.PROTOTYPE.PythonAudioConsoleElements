# Principles — PROTOTYPE.PythonAudioConsoleElements

A TypeScript / Web Audio channel strip (what the launcher opens). A read-only snapshot of the Python/Tkinter
widget library is archived beside it under `archive/python-snapshot/`, outside the app. Ecosystem rules are the root's —
[Soft Apps](../../../../../../../Documentation/%F0%9F%8F%9BPhilosophy/Soft%20Apps/readme.Soft%20Apps.md),
[Refusal over fabrication](../../../../../../../Documentation/%F0%9F%8F%9BPhilosophy/Doctrine/readme.Refusal%20over%20fabrication.md) — cited, not copied.

| Principle | Kept by |
|---|---|
| **One signal path, drawn as a console reads it.** Source → low shelf 120 Hz → peaking 1 kHz → high shelf 8 kHz → pan → gain → analyser; the meter reads post-fader. | `src/audioEngine.ts` graph (:35–:49); `test/audioEngine.test.mjs` |
| **Keep going on an error.** Stopping an already-stopped source is swallowed; the WYSIWYG launcher prints a failure instead of closing the showcase; one widget that fails to render is logged and the rest render. | `stopAudio()` (`src/audioEngine.ts:99`); `launch_wysiwyg()` (`archive/python-snapshot/Elements.py:19`), `_render_node()` (:142) |
| **The app is only what ships.** The launcher's page is the strip; code it does not load is archived, not mixed in, and `publish` keeps it off the site. | `display.json` `publish`; `archive/README.md` |
| **A widget is data.** Every zoo entry is a JSON presentation; the showcase renders the folder tree, not a hand-written list. | `9_Zoo/`; `build_notebook_tree()` (`archive/python-snapshot/Elements.py:66`) |
| **One fake, shared.** The sibling packages are stood in for by one import hook, used by pytest, the showcase and the smoke test alike. | `mock_init.py` (`MockFinder` :238, `SHAPES` :182); `conftest.py`; `Elements.py`; `test_reg.py` |
| **A test file never rewrites `sys.modules` at import** — pytest imports every test file while collecting, so it would swap the stubs for the whole run. | `test_mock.py` header |
| **A stand-in models a shape, never a result it cannot know.** `build` returns the frame, the bus delivers, `Config.get` answers the default; widget *registration* is left to the real `oaGui` and its tests are named, not faked green. | `_BaseWidgetCreator` (`mock_init.py:45`), `_EventBus` (:115), `_Config` (:136); `KNOWN_FAILURES` (`conftest.py:49`) |
| **An expected failure is strict.** The day one of the three passes, the run goes red and the entry must come out. | `pytest_collection_modifyitems()` (`conftest.py:62`) |

## Where it does not hold

- **Settings made before the first Start are lost.** `init()` (`src/audioEngine.ts:27`) makes new nodes; only gain and frequency are applied, not pan or EQ.
- **The archived Python tree is tested against stand-ins.** 106 tests pass against `mock_init.py`'s shapes; none runs against the real
  `oaGui`, `oaStyle`, `oaComBroker`.
- **The repository name says "Python"**; the page it opens is TypeScript. Renaming a repository is an owner call.
- **The showcase still raises in Tk callbacks**: `composite_horizontal_dial_value`'s `draw_f_label` calls `.upper()` on a multilingual label dict (45 times), and `fader_bar_graph` compares a float with a `MagicMock` (14) — every widget renders, these fire afterwards.
