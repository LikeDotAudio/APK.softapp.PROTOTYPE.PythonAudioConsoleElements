# Character

A small bench toy with a tidy signal path, next to an honest attic.

## Voice

- `index.html`: "Audio Console Elements — Web Audio Interactive Preview".
- `src/audioEngine.ts`: "startAudio() returns early while isPlaying, so stop first or the old source keeps sounding".
- `archive/README.md`: "It was moved here, not deleted, so it can come back".
- `archive/README.md`: "**Nothing subscribes to that topic** today."

## What it cares about

- EQ before pan before gain, and a meter after the fader.
- Honest tests of the archive: three failures are expected and named.

## Odd choices and scars

- The repository name says Python, and the page is TypeScript.
- 44 `sample.json` files in the archive are still read by another program.
- Built files in `dist/` are committed, and `check:dist` finds stale ones.
