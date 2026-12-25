# Development ideas visible in the code

Roadmap items are only in the APK.audio `roadmap.htm`. History here cites ROAD-3452, ROAD-3729 and ROAD-3762.

| Idea | Where | Reason |
|---|---|---|
| Widgets as data | `9_Zoo/*.json` | A layout can change without code. |
| Small TypeScript widgets | `src/components/` | One class for one control. |
| Optional shared SDK | `sdk?.describe` | The page still works alone. |
| One stand-in for missing packages | `mock_init.py` | The archive stays testable. |
| Callback types for faders and buttons | `src/types.ts` | Named for controls that the page does not have yet. |
