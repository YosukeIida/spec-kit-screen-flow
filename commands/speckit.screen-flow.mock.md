---
description: "Draw every screen state of this feature as a mock you can tap through: one HTML file anyone can open, plus a Claude Design canvas when the agent can publish one"
---

# Screen flow mock

## User Input

```text
$ARGUMENTS
```

Consider the user input before proceeding (if not empty). It may narrow the screens to draw or point at an implementation to read.

## Goal

spec.md says what must work, and plan.md's Screens table lists the screens and the states a user can see. This command draws them, so that a reviewer can answer without running the app:

- what each screen looks like in each state (loading, failed, empty, a menu open, ...)
- which screen opens when each control is tapped, including failures and what the app does on its own, drawn as a flow map: an arrow from each control to the screen it opens, as Figma draws prototype connections, with a control that repeats across a flow's screens drawn once
- every state of each part, side by side
- the layout spec a developer builds from: component tree, gaps, padding, sizes, radii and tokens

The page that shows them is the generator's, and it behaves like Figma: the flow map opens fitted to the window and pans and zooms like Figma's canvas, clicking a screen keeps its arrows highlighted, and Play opens one screen to tap through. gen.py supplies the screens, the sheets, their links, and where each screen sits on the map.

Draw only the screens this feature adds or changes. Existing screens that the flow passes through are drawn from the code, or drawn as stand-ins that say so on the screen.

## Outline

1. **Setup.** From the repository root run `.specify/scripts/bash/check-prerequisites.sh --json --paths-only` (PowerShell: `.specify/scripts/powershell/check-prerequisites.ps1 -Json -PathsOnly`) and parse `FEATURE_DIR`, `FEATURE_SPEC` and `IMPL_PLAN`. The paths below are under `FEATURE_DIR`.

2. **Read the sources.**
   - plan.md `## Screens` (screen, user stories, visible states, mock). If plan.md has no Screens section, take the screens from the user stories and acceptance scenarios in spec.md that involve the UI.
   - spec.md: user stories, acceptance scenarios, edge cases.
   - data-model.md: state diagrams, if any. Each state the user can see needs a screen.
   - The app's code for the screens, menus and sheets the feature touches: their items, their loading, failure and empty branches, and the app's colour, type, spacing and radius tokens. Never draw from screenshots or memory. Where plan.md or spec.md changes a screen, they override the code.

3. **Write the inventory in your reply before any code.**
   - Screens, one line each, named with their state ("Chat, agent working"). Everything that looks different to the user is its own screen: an open menu, a popover, a sheet, a toast, sending, failed, empty, and a menu opened while work runs.
   - Parts and their states.
   - Transitions: screen, control, the screen it opens. When a control has nowhere to go, add a screen or mark it "not drawn" with the reason.
   - Flows: group the screens by user task, and within each flow say which screens are the steps of its main path and which are variations of a step (another state, or a menu or sheet opened from it). This becomes the layout (see "Laying out the flow map").
   - Where each piece of information is shown. Show each piece once (a usage ring and a bar in its popover, or a failure sentence and a warning icon, should not say the same thing twice).
   - The same for controls: one control per action on a screen, and no control that only opens the screen already shown (a Chat button on the chat screen).
   - What you will not draw (unchanged states, screens outside this feature). Repeat it in the report.

4. **Write `mock/gen.py`** (edit it if it exists). Follow the structure of `.specify/extensions/screen-flow/examples/chat/gen.py`, a chat page with 24 screens: tokens as constants, each part as a function, and screens and sheets composed from the parts, so that a part cannot drift between screens. Keep its first lines, which import `Mock` from `.specify/extensions/screen-flow/scripts/python/screen_flow.py`.
   - `Mock(name, title, colors, font, css, created, size, sheet_width)`: `title` names the page in two to four words ("Chat mock"). `colors` holds `canvas`, `fg`, `muted`, `accent` and `border`. `css` holds the rules every screen and sheet relies on (`a.hot` and the like). `created` is the time you first make the mock, and stays fixed.
   - `m.screen(id, title, root, links)` for each screen. `links` holds `(control, "#target")` for each drawn transition, `(control, "#target", "back")` for one that closes or dismisses back to an earlier screen (an overlay's backdrop, Cancel, Done, a toast going away), and `(control, None, what happens)` for each one not drawn. The flow map draws tap arrows solid, back arrows dashed (hidden until the viewer turns them on), and "(by itself)" arrows dotted.
   - `m.sheet(id, title, root, height, "parts")` and `m.sheet(id, title, root, height, "spec")` for the sheets.
   - `m.build(flows, __file__)` at the end. `flows` lists `(flow title, grid)` in the order a user meets them; a grid is a list of rows, each a list of screen ids or `None` for an empty cell, written so that it looks like the map:

     ```python
     ("Reading and the header", [
         ["Chat",     "Chat-FoldOpen"],
         ["Chat-New", "Chat-Context"],
         [None,       "Chat-ModelMenu", "Chat-Switched"],
     ]),
     ```
   - Write no comments in gen.py. What a screen shows belongs in the screen, and the decisions behind it belong in the inventory and the report, where a reviewer reads them.

5. **Link from plan.md.** In the Screens table, set Mock to `[mock](mock/index.html#<screen id>)`, pointing at the screen in its default state. If plan.md has no Screens section, add one at the end:

   | Screen | User stories | Visible states | Mock |
   |---|---|---|---|

6. **Build** with `"${SPECKIT_PYTHON_EXECUTABLE:-python3}" FEATURE_DIR/mock/gen.py`. It writes `mock/index.html` and stops with an assertion when:
   - a screen's hot links and its `links` disagree
   - a link points at a screen that does not exist
   - a part or spec sheet contains a link
   - a screen sits in no flow, or in two cells, or a flow is not a grid
   - plan.md has no Screens section, or its Mock column links a screen id that does not exist

   Fix gen.py or the table until it passes. The build also prints the Screens rows that link no mock. Give each of them a link unless it is system UI.

7. **Look at it.** If you can drive a browser, open `mock/index.html` and check:
   - The flow map shows every flow, side by side with its name, on opening (Shift+1 brings it back). Click a flow's name to zoom to it: its main path reads left to right, and each column holds one step with its variations below it. Point at a few screens: each arrow leaves the control the table names. A control that repeats on later screens of a flow (the header's buttons, the composer) shows its arrow only on the first of them until you point at the others. Click one screen: its arrows stay highlighted after the pointer leaves, until you click empty space or press Esc.
   - Each screen shows nothing twice (the same information, or two controls for one action), and no text is cut so short that items can no longer be told apart.
   - Nothing on the part and spec sheets is clipped or overlapping.
   - Play on one screen, tap through a few controls, and tap outside one overlay.

   If you cannot drive a browser, say in the report that the rendering was not checked.

8. **Publish to Claude: only when you have Claude's Artifact tool.** Agents without it skip this step; `index.html` holds everything.
   - Publish `mock/index.html` as an Artifact page, as it is: the flow map, the tap table, the sheets and Play in one link. It is generated, so change gen.py and rebuild rather than editing the page, and keep its colours, which are the app's own, in one theme. Later runs publish the rebuilt file to the same URL.
   - Publish the Design canvas: run `gen.py --canvas <scratch directory>` and publish `<scratch directory>/project/`. Create it from the Design artifact type, send `canvas.json` and `Main.dc.html` in the first publish, and the rest in the second. Later runs publish the changed files to the same URL. The canvas holds the same screens and sheets as boards that people can edit in Claude Design, and Play follows the links, but it has no arrows.
   - Never write the canvas into the repository.

9. **Report:**
   - the path of `mock/index.html` (`#<screen id>` opens one screen alone)
   - the canvas link, if one was published
   - the inventory decisions, such as the controls that had nowhere to go
   - what was not drawn
   - what was not checked

## Rules

### Screens

- Phone screens are 390 × 844 unless the app targets another size (`size` in `Mock`).
- A control that opens another screen is `<a class="hot" href="#<screen id>">`, and the `<a>` itself is styled as the control. Never put a `<button>` inside it, or the link stops working.
- For overlays (menus, popovers, sheets), make the dimmed backdrop an `<a>` back to the screen that opened the overlay, and mark that link `"back"`. A menu opened while work runs returns to the working screen. Put no links on the screen behind the backdrop: the backdrop blocks them on the device too, and listing them would bloat the table.
- For transitions without a tap (sent, upload finished, the agent asks), write "(by itself)" in the control column. Cover the screen with a transparent full-size `<a>` to the next screen, so that Play can follow the flow. If a screen has two or more such transitions, draw one and list the rest as not drawn.
- The tap table lists every control on every screen. List the controls that leave the mock (back to a list) or change nothing as not drawn.
- Lay out screens and parts with `display:flex`, `gap` and `padding` in inline styles, and position only overlays absolutely. The layout then reads like Figma's auto layout in the canvas's property panel.
- Shorten text only so far that what remains still tells items apart. A path drops whole folders from the middle and keeps its last folders (`~/workspace/…/webapp/dashboard`); it is never cut off at the end.
- Draw no fake status bar or keyboard. Leave the top inset empty.
- Hit areas are at least 44 × 44. Icon-only controls carry `aria-label`.
- Text contrast is at least 4.5:1. Use the muted colour, not the dim one, for explanatory text.
- When you borrow from another product, take only placement and interaction, not its logos or brand colours.

### Laying out the flow map

A reviewer reads the map to answer "how did the user get here, and what else can happen at this step?". Place each screen so that its position answers it. You place them, not the generator: which screen is a later step and which is another state of the same step is a matter of meaning that the links do not carry. These are the conventions designers use for screen flows in Figma (RATP Smart Systems, "How user flows became the core of our powerful filing system in Figma", 2022; goodpractices.design, "Organisation"; Figma Help Center, "Use sections in prototyping"):

- **One flow per user task** (reading, sending, attaching, ...), named by the task, as Figma's sections group the frames of one user flow. The generator frames each flow, writes its name over the map at a size that stays readable when zoomed out, and places the flows in reading order, wrapped to about the shape of a screen. List them in the order a user meets them.
- **Left to right means later.** The first row is the flow's main path, one column per step, starting at its entry screen on the left.
- **Top to bottom means another state of the same step, never later.** Below a screen, in its column, put the same screen in another state (empty, loading, failed) or a menu, popover or sheet opened from it.
- **A branch continues on its own row.** What follows a variation sits to its right (Model menu, then Model switched). Use `None` to leave cells empty so that each step keeps its column.
- **Distance shows relation**: the generator puts the variations of a step closest, steps further apart, and flows in separate frames. Do not add spacing of your own.
- **A control that repeats is drawn once per flow.** When the same control, in the same place on the screen, opens the same screen from several screens of a flow (a header button, the composer), the map draws its arrow on the first of them in reading order, and the others show theirs when pointed at or selected. This is Figma's handling of matching interactions and RATP's rule 5, "specify a recurring interaction only once". The scope is one flow, so that zooming to a flow still shows every transition that leaves it. Give a repeated control the same name in `links` on every screen, so that the map recognises it.
- Each screen sits in one cell. A screen that several flows reach sits in the flow where it first happens; arrows from the other flows lead to it.
- Arrows that run right to left within a flow are the hard ones to follow. A loop back (answer the question, work resumes) is fine; when many arrows run backwards, reconsider which screens are steps and which are variations.

### The page

The viewer behaves like Figma because the people who review designs already know Figma, and need nothing explained.

- The flow map, its arrows, selection, zoom and Play come from `screen_flow.py`. gen.py's `css` styles the screens and sheets and never the `sf-` classes; the build stops when it does.
- When the page itself needs another behaviour, say so in the report rather than editing the copy under `.specify/extensions/`, which a reinstall replaces.

### Part sheets

- One sheet per part, with each state in its own cell and a one-line caption. No links.
- The cells of a row fit inside the sheet's inner width (sheet width minus padding), and the sheet's height exceeds its content. Overflow is clipped and silently disappears.

### Spec sheets (what a Figma handover holds)

- A tree per component: nesting, direction, gap, padding, alignment, sizing (fixed, hug or fill) and radius on each node.
- Draw the component at 2× (`zoom:2`). Shade padding with `box-shadow: inset 0 0 0 <padding>px` in a translucent colour, show gaps as bands of the same width in place of `gap`, and label sizes and radii with small tags that do not overlap.
- Concentric corners: when a rounded container holds a rounded child in its corner, the container radius equals the inset plus the child radius (a circle's radius is half its diameter). Assert this in gen.py. If the top and bottom corners hold different children, add inset until both hold.
- A tokens sheet: colours (name, value, where used), type sizes, spacing steps and radius steps. Use the app's own tokens even when the organisation has a default design system, and say so in the report.
- Keep every value as a constant in gen.py, and use the same constants for the screens, parts and specs.
