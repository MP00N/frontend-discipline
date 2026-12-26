# Do not hand-roll: check these libraries first

**Rule: before writing a generic UI component, check this table.** If it is here, use the
library — do not write it from scratch. Hand-rolled wheels are slow, ugly, and always missing
states (empty, loading, error, disabled, keyboard, focus, screen reader).

Ten libraries, all MIT, 100k-star class, actively maintained (verified 2026-12).

| Need | Use | Package | Repo |
| --- | --- | --- | --- |
| toast / message popup | Sonner | `sonner` | github.com/emilkowalski/sonner |
| command palette / search panel | cmdk | `cmdk` | github.com/pacocoursey/cmdk |
| OTP input | input-otp | `input-otp` | github.com/guilhermerodz/input-otp |
| number roll | NumberFlow | `@number-flow/react` | github.com/barvian/number-flow |
| carousel | Embla Carousel | `embla-carousel` | github.com/davidjerleke/embla-carousel |
| drag sort | dnd-kit | `@dnd-kit/core` | github.com/clauderic/dnd-kit |
| calendar / date picker | DayPicker | `react-day-picker` | github.com/gpbl/react-day-picker |
| file drop upload | React Dropzone | `react-dropzone` | github.com/react-dropzone/react-dropzone |
| data table | TanStack Table | `@tanstack/react-table` | github.com/TanStack/table |
| tooltip / positioning | Floating UI | `@floating-ui/react` | github.com/floating-ui/floating-ui |

## How to use them

1. **Check the table first.** A hit means use the library; do not hand-write a `position: fixed`
   toast, do not write an `overflow-x: scroll` carousel.
2. **Not in the table → write it by hand**, and still follow the UI baseline (spacing, radius,
   hit area, motion timing).
3. **Keep control of the styling.** Most of these are headless or low-style (cmdk, dnd-kit,
   TanStack Table, Floating UI). Style them with your own tokens; never import a second design
   system.
4. **Do not pull in a whole library for one button.** Buttons, inputs and cards are not in the
   table — write those, in under 30 lines.

## Do not

- Use `alert()` / `confirm()` / `prompt()` as UI.
- Use `<details>` as a dropdown menu — the keyboard and focus behaviour is wrong.
- Position popovers by hand with `position: absolute` (overflow clips them) → Floating UI.
- Fake toast enter/exit with `setTimeout` → Sonner.
- Cover your token system with an all-in-one UI framework.

## Note

This rule came from a community thread ("stop letting AI hand-roll components"). Every library
here was checked to exist; stars and licences were accurate in 2026-12. Libraries keep moving —
check the repo's last commit before relying on one.
