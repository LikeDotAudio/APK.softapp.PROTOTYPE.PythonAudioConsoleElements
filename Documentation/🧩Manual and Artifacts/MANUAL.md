# Manual: Console Elements

This manual uses Simplified Technical English.

## Purpose

The page is one audio channel strip in your web browser. A test signal goes through an EQ, a pan control and a gain control. A meter shows peak and RMS levels.

## Before you start

- Use a current Chrome, Edge, Firefox or Safari.

WARNING: The test signal comes from your speakers. Set a low volume on the computer first. Remove headphones from your ears at the first start.

## Start

1. In APK OS, open "Console Elements" in the group "Utilities", sub-group "Widgets".

## Operate

1. Select a waveform.
2. Set the frequency from 100 Hz to 2000 Hz.
3. Press "Start Audio Signal".
4. Drag a knob up or down with the mouse. You can also use the mouse wheel.
5. Press "Stop Audio Signal" to stop.

CAUTION: Move the EQ and pan knobs after you press Start. Settings from before the first start are not applied.

## Screen

![Channel strip](../%F0%9F%93%B8Shots/console-strip.png)

| Control | Range | Function |
|---|---|---|
| HIGH | -15 to +15 dB | Shelf at 8 kHz |
| MID | -15 to +15 dB | Peak at 1 kHz, Q 1 |
| LOW | -15 to +15 dB | Shelf at 120 Hz |
| PAN | -1 to +1 | Left to right |
| GAIN | -40 to +10 dB | Level after pan |
| Meter | 24 segments | Green, amber above 70 percent, red above 88 percent |

## Archived Python widgets

The folder `archive/python-snapshot/` holds an old Tkinter widget library. The page does not use it. Read [archive/README.md](../../archive/README.md). To run its tests, run `python3 -m pytest` in this repository.

## Troubleshooting

| Problem | Cause | Action |
|---|---|---|
| A problem card about Web Audio | The browser has no Web Audio. | Use a current browser. |
| No sound | The computer output is muted. | Check the computer volume. |
| The knobs do not move on a touch screen | The knobs use the mouse only. | Use a mouse. |
| The page shows no controls | `dist/app.js` did not load. | Serve the page from a web server. Run `npm run build`. |

## Limits

- There is no mute or solo control on the page.
- The frequency control has no effect on white noise.
- The archived widgets run only against stand-in modules.
