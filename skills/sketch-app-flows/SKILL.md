---
name: sketch-app-flows
description: Generate a native editable Sketch document for app flows, screens, dialogs, states, or a clickable design walkthrough using the app's design library.
---

<!-- ai-playbook:skill name=sketch-app-flows v=1 -->

# Generate editable Sketch app flows

## Choose what the document demonstrates

Use the app's code, routes, requirements, tests, and running UI to map the requested journeys. For a proposed flow, use the brief and relevant existing screens as references. Identify entry, decisions, dialogs, blocked or failed states, recovery, and outcome where applicable. Pick representative states and viewports, reuse equivalent frames, and record intentionally omitted branches. For an existing app, capture the relevant states using isolated fixtures. Use synthetic data and stub side effects such as delivery where needed.

## Build the native document

- Use Sketch's native API through a connected [Sketch MCP server](https://www.sketch.com/docs/mcp-server/) or a macOS Sketch plugin runner. Reuse project tooling when present. [Sketch's CLI](https://developer.sketch.com/cli/) can run plugins with a valid license and export frames. Use screenshots as visual references for the editable reconstruction.
- Build named frames, editable text, vector artwork, and semantically grouped layers. Use linked Symbols, supported overrides, and design variables from the app's approved library. Compose custom screens and dialog shells from native layers and document approximations. Keep library sources intact when creating consumer documents.
- For Kerf apps, locate the selected workspace package's installed `@kerfjs/ui`. Read its `docs/design/sketch/README.md` and `docs/design/sketch/coverage.md`, then use that version's `docs/design/sketch/Kerf-UI.sketch`. If the installed version exposes linked Variant Sets, follow its documented import method and select the relevant `State` and `Theme`. For versions documenting the detached-set path, place instances of the selected child masters and keep the imported set itself off the canvas. Consult the installed catalog or the app for shells absent from the Library. Other projects use their own design libraries.
- Give multi-state documents an index that maps reviewable paths to named frames. For clickable flows, attach prototype links directly to their visible controls where Sketch supports this. Otherwise keep the hotspot in the smallest group that moves with the control and name it for its action. Preserve frame and layer IDs when updating a reviewed document.

## Verify and preserve the baseline

Save, reopen, and check the important text and Symbol overrides, Library links, and prototype targets. Confirm that hit areas cover the intended controls and that representative edits are practical. Export and visually compare the important frames with the source references. Disclose fixture behavior, approximation, and any verification limits.

Before handing over the editable file, save a byte-for-byte copy of the verified `.sketch` file as a clearly named baseline or record an immutable Workspace revision the reviewer can access. Keep it in the agreed review location so it survives across sessions. Keep frame previews with the baseline when practical. Identify the editable file and baseline explicitly in the handoff. The user can save edits directly to the editable file. Leave prior baselines intact unless the user asks to retire them, and do not publish documents or share links without authorization.
