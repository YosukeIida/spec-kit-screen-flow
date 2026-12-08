# Screen Flow Mock extension for Spec Kit

A [Spec Kit](https://github.com/github/spec-kit) extension that draws the screens of a feature as a mock you can tap through. It adds one command, `speckit.screen-flow.mock`.

Spec Kit's spec and plan say what must work and which states a screen has. This command draws them:

- every state the user can see as its own screen (menus open, sending, failed, empty, ...)
- a flow map, also called a wireflow: every screen with an arrow from each control to the screen it opens, as Figma draws prototype connections
- a table of where each tap goes, with the transitions the mock leaves out and why
- a sheet per part with its states side by side
- spec sheets with what a Figma handover holds: component tree, padding, gaps, sizes, radii and tokens

## What you get

```
specs/<feature>/mock/
├── gen.py       the source: tokens, parts as functions, screens, sheets, links
└── index.html   one page that opens in any browser, no server
```

`index.html` opens on the flow map, a canvas fitted to the window. Each flow (one user task) is a named frame: its main path runs left to right, one column per step, and below each step sit its other states and what opens from it, as designers lay out screen flows in Figma. Click a flow's name to zoom to it. Drag or scroll to move around it, pinch or Cmd/Ctrl + scroll to zoom at the pointer, and use Figma's shortcuts: Shift+1 fits everything, Shift+2 the selected screen, Shift+0 is 100%. Each arrow starts at the control you tap, and a control that repeats across a flow's screens (a header button, the composer) draws its arrow on the first of them, as Figma shows one of matching connections: solid for a tap, dotted for what the app does by itself, dashed for closing or going back (off until you turn it on). Pointing at a screen shows all of its arrows, with the control names; clicking a screen keeps them until you click empty space or press Esc. On the map a click selects a screen, as in Figma's prototype view; Play opens a screen alone, and there its controls move to the next screen. Below the map are the tap table and the sheets. Opening a screen (`index.html#<screen id>`) shows it alone, and its controls open the next screen, so you can tap through the flow. The command links each row of plan.md's Screens table to its screen.

When the agent is Claude with the Artifact tool, the command also publishes `index.html` as an Artifact page, and the same screens and sheets as a Claude Design canvas that people can edit (without the arrows). Other agents produce `index.html` only, which holds everything.

## Install

Requires Spec Kit 1.4.0 or later in a project set up with `specify init`.

```bash
specify extension add --from https://github.com/YosukeIida/spec-kit-screen-flow/archive/refs/tags/v0.1.0.zip
```

Then run `/speckit-screen-flow-mock` (Codex: `$speckit-screen-flow-mock`) after `/speckit-plan`. The extension also registers an optional `after_plan` hook, so the plan command offers it.

The generator is one Python file with no dependencies (Python 3.9 or later). It runs with `$SPECKIT_PYTHON_EXECUTABLE` when set, otherwise `python3`.

It pairs with the [design-diagrams preset](https://github.com/YosukeIida/spec-kit-preset-design-diagrams), which adds the Screens table to plan.md. Without the preset, the command takes the screens from spec.md and adds the table to plan.md before it builds.

### Teams on several agents

Extensions reach only the active integration. With Spec Kit's documented team setup (commit `--integration none`, each member runs `specify integration switch <key>`), the switch renders this command into that agent's skills. `.specify/extensions/screen-flow/` holds the generator and the example, and is committed with the rest of `.specify/`.

## How it checks itself

`gen.py` stops with an assertion when the tap table and the links drawn on the screens disagree, when a link points at a screen that does not exist, when a part or spec sheet contains a link, when a screen sits in no flow or in two cells, when a flow is not a grid, or when plan.md has no Screens table or links a screen that does not exist.

## Example

`examples/chat/gen.py` is the chat page of an iOS client for coding agents: 24 screens, 4 part sheets and 4 spec sheets. Copy it into a project's `specs/<feature>/mock/` and run it to see the output.

## Why the page works this way

The command's "Laying out the flow map" holds the layout rules and their sources. These notes cover what the generator does on top of them, so that a change to `screen_flow.py` keeps the reasons. The code carries no comments.

- The viewer copies Figma (canvas, prototype connections, sections, shortcuts) because the people who review designs already know Figma.
- Flows are placed in reading order and wrapped to about the shape of a screen. Stacking the example's four flows in one column made the map twelve screens tall, and Fit showed it at 5%; side by side it shows at 16%.
- Flow names sit outside the scaled map at a constant size, as Figma draws section names, so they stay readable when zoomed out.
- An arrow enters a side edge of the screen it opens, never the top or bottom, which face the 56px gap to the next variation. An arrow to a screen in the same column loops through the gutter on its right. Arrows into one edge are spread along it.
- A repeated control is recognised by its name in `links`, its position in the screen's element tree and the screen it opens, which is how Figma matches interactions (same name, same hierarchy, same destination). Only taps are merged: each overlay's backdrop closes its own overlay. Merging across the whole map dropped every arrow of the example's More menu, which the Sending flow had reached first, so the scope is one flow.
- Pan and zoom are one `translate() scale()` on the map, as Figma's viewport works. CSS `zoom` changes layout and hit testing at every step. Safari reports a pinch as gesture events instead of Ctrl + wheel, so both are handled. Moving focus to a control off the view would scroll the clipped box, so that scroll is turned into a pan.
- Arrows are measured in the map's coordinates, so they move and scale with it. A screen opened in Play is fixed to the viewport, so measuring waits until it closes.
- The page keeps the app's own colours in every viewer theme and declares the matching `color-scheme`, so that scrollbars and checkboxes follow the app rather than the viewer's light or dark mode.

## Limits

- Whether the drawing matches the app and the spec is checked by the agent and by you, not by the generator.
- Tested with Spec Kit 1.4.8 and Claude Code. The Codex and Antigravity integrations receive the same text but have not been run.

## License

MIT
