# Principles — PROTOTYPE.PythonAudioConsoleElements

Two prototypes in one repo — a TypeScript / Web Audio channel strip (what the launcher opens) and a read-only
snapshot of the Python/Tkinter widget library. Ecosystem rules are the root's —
[Soft Apps](../../../../../../../Documentation/%F0%9F%8F%9BPhilosophy/Soft%20Apps/readme.Soft%20Apps.md),
[Refusal over fabrication](../../../../../../../Documentation/%F0%9F%8F%9BPhilosophy/Doctrine/readme.Refusal%20over%20fabrication.md) — cited, not copied.

| Principle | Kept by |
|---|---|
| **One signal path, drawn as a console reads it.** Source → low shelf 120 Hz → peaking 1 kHz → high shelf 8 kHz → pan → gain → analyser; the meter reads post-fader. | `src/audioEngine.ts` graph (:35–:49) |
| **Keep going on an error.** Stopping an already-stopped source is swallowed; the WYSIWYG launcher prints a failure instead of closing the showcase; one widget that fails to render is logged and the rest render. | `stopAudio()` (`src/audioEngine.ts:99`); `launch_wysiwyg()` (`Elements.py:19`), `_render_node()` (:142) |
| **A widget is data.** Every zoo entry is a JSON presentation; the showcase renders the folder tree, not a hand-written list. | `9_Zoo/`; `build_notebook_tree()` (`Elements.py:66`) |
| **One fake, shared.** The sibling packages are stood in for by one import hook, used by pytest, the showcase and the smoke test alike. | `mock_init.py` (`MockFinder` :238, `SHAPES` :182); `conftest.py`; `Elements.py`; `test_reg.py` |
| **A test file never rewrites `sys.modules` at import** — pytest imports every test file while collecting, so it would swap the stubs for the whole run. | `test_mock.py` header |
| **A stand-in models a shape, never a result it cannot know.** `build` returns the frame, the bus delivers, `Config.get` answers the default; widget *registration* is left to the real `oaGui` and its tests are named, not faked green. | `_BaseWidgetCreator` (`mock_init.py:45`), `_EventBus` (:115), `_Config` (:136); `KNOWN_FAILURES` (`conftest.py:47`) |
| **An expected failure is strict.** The day one of the four passes, the run goes red and the entry must come out. | `pytest_collection_modifyitems()` (`conftest.py:64`) |

## Where it does not hold

- **The Python tree is tested against stand-ins.** 97 tests pass against `mock_init.py`'s shapes; none runs against the real
  `oaGui`, `oaStyle`, `oaComBroker`.
- **`StateManager.get_state()` hands out its live dict** (`oaGuiEditorWYSIWYG/Core/state.py`) while its test expects a copy —
  an open owner decision, held as a strict xfail.
- **The manifest name says "Python"**; the page it opens is TypeScript and shares no code with the Python tree.
- **The showcase still fails five fader renders** (`_CustomHorizontalFader`: a `dict` passed to `float()`) — a widget bug, not a mock gap.
