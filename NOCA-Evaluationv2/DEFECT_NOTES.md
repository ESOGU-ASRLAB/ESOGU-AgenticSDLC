# Fix notes for UX1, UX2 and UX3

For ASRLab Studio maintainers. **Nothing has been applied** to `ASRLab-Windows` or `ESOGU-AgenticSDLC`. The patches are in `patches/`, made against ASRLab-Windows commit `6281761d`. Each one stands alone, and all three can be applied together.

| Patch | Change |
|---|---|
| `UX1-hide-create-project-when-read-only.patch` | `dashboard/app.js`: hides the "Create or import a project" section in read-only mode, like its neighbours |
| `UX2-clear-message-on-navigation.patch` | `dashboard/app.js`: clears `#message` when the user moves to a different section |
| `UX3-read-only-message-wording.patch` | `orchestrator/native_dashboard.py:705`: "This dashboard is read-only; no changes were made" |

To review one: `git apply --check <patch>`, then `git apply <patch>` on a branch.

## What was checked

`git apply --check` passes for all three. A throwaway patched copy was then compared with the original in headless Chrome (`evidence/patch_check.json`):

| Check | Original | Patched |
|---|---|---|
| Create button visible in read-only mode | yes | no |
| Create button visible when changes are allowed (simulated in the page) | yes | yes |
| Refusal text | "Read-only endurance monitor; mutations are disabled" | "This dashboard is read-only; no changes were made" |
| Message after opening Chat | still shown | cleared |
| Message after selecting the same section again | still shown | still shown |

The downstream (4), Linux controller (7) and ported (59) unit tests pass on both copies. The Linux-only suites were not run on the patched copy.

## Before merging

- **Server check stays.** UX1 only changes the display. The 405 refusal is what protects the data.
- **UX3 is still English only.** Showing it in Turkish needs an entry in `i18n.js` and a `t()` call where `request()` raises the error.
- **UX2 leaves two gaps.** The message still appears at the page bottom. A request that fails after the user has moved on can still show its error in the new section.
- **Update the regression script.** `scripts/noca_ui_tests.py` looks for the button and for the text "mutations are disabled". After these patches it would stop at the missing button, and its UX2 check would pass without testing anything.
- **AgenticSDLC.** UX1 and UX3 apply there with `git apply -p2`. UX2 does not, because its `setActiveTab()` is different; make that change by hand.

## Also seen, not patched

The chat Copy button becomes hard to read on hover: dark text on dark blue (`screenshots/native/defects-1-10.png`). The general hover rule at `style.css:834` sets the background, while `chat.css:156` keeps the muted text colour. NOCA did not report this.
