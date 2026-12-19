# Interaction details

Read before deciding any interaction behavior, and run the self-check below
before any check build. These defects were found only by the user holding the
build (hover invisible, a menu anchored at the row edge, a highlight after a
mouse click, a slippery swipe, haptics too strong, a pointing hand on a
checkbox); the owner and the reviewer find them first.

## Reference behavior is the default

No new question to the user. For every interaction decision (menu anchor,
swipe, undo, date picking, selection, keyboard flow, empty state) the owner
picks the behavior of the well-known apps and names two of them in the
decision (`Qn` entry or `Ruling:`): Apple Calendar, Reminders and Mail,
Things, Linear, Gmail, and Material or HIG guidance. Example:
`Q9 — context menu opens at the pointer; Reminders, Mail`.

The user or the plan asks for something that departs from them → warn once,
in the next form or the ruling, with the two references and what they do, then
proceed with the user's call. Never block, never ask twice, never re-argue.

## Self-check (before any check build)

Run on the device-free surface (desktop run, renders at device sizes, a
semantics test); a row only a device can answer goes on the device-only list.
Ledger one line: `interaction: checked 6/6 @ <sha7>`, gaps named.

1. **Input modality**: focus ring and highlight show under keyboard only
   (`:focus-visible` style). A menu, popover or calendar opened by mouse or
   touch has no pre-highlighted item; opened from the keyboard it highlights
   the first item.
2. **Anchor**: menus and popovers open at the pointer or touch point, never at
   the row edge, and flip to stay on screen.
3. **Hover**: every hover target shows a visible change on pointer devices,
   measured against its rest state, not judged "present" by eye.
4. **Cursor**: an arrow on native-style controls (checkbox, button, row); the
   pointing hand only for links.
5. **Swipe**: one detent per revealed action and one haptic tick per reveal;
   friction that is not slippery.
6. **Haptic strength**: the lightest value that is still felt; ticks lighter
   than confirmations.

Rows 5 and 6 and the hover style are feel-only: ship them as 2–3 variants
behind a live switch, never one guessed value (`prototype` § 2).
