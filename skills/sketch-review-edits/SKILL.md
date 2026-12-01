---
name: sketch-review-edits
description: Read back a user's saved Sketch edits or pinned annotations and report visual and conceptual changes against an earlier revision. Use for in-place edits and revised copies.
---

<!-- ai-playbook:skill name=sketch-review-edits v=1 -->

# Review saved Sketch edits

## Identify the revisions

Use the user's saved file, or the identified Workspace revision, as the current design. Find the handoff baseline, the user-supplied original, or a trusted earlier revision from version control, Sketch Workspace history, or a backup. Compare the latest saved state to the last agreed baseline. Keep both revisions intact. APFS alone does not guarantee a usable prior version. If a native baseline is missing, use earlier exports for visual comparison and disclose the missing structural evidence. If all earlier evidence is missing, summarize the current design and annotations without assigning authorship or claiming a diff.

## Read visual and structural changes

1. For two local Sketch archives, run `python3 "<skill-directory>/scripts/compare.py" "<baseline.sketch>" "<edited.sketch>"`. The read-only helper matches saved page and layer IDs, inventories semantic fields, and includes prototype links even when their layers are unchanged. Canvas origins are available for position-only hierarchies. It skips foreign Symbol definitions and editor-only selection or expansion state. Treat its results as candidates to inspect. For renamed or regenerated documents with different IDs, match relevant frames and layers by name, content, and visual evidence, and disclose the weaker match.
2. Export both revisions with `sketchtool export frames "<file>" --output="<separate-directory>"` or equivalent Sketch rendering. Use equal scales and font availability. Compare frame images to confirm visible changes. Review screenshots alongside structural differences such as group membership, text and Symbol overrides, sizing, styles, order, and prototype flows. Distinguish renderer differences from design edits.
3. For a Workspace document with comments, read the requested threads using Sketch MCP's [`get_comments`](https://www.sketch.com/docs/mcp-server/#get_comments) when connected. Local review notes may be named text layers beside frames. Report which notes you could read.
4. Check controls that moved, resized, or were replaced against their prototype targets and hit areas. An unchanged destination can still have a misplaced hotspot. Check the visible control and hotspot in the same coordinate space, or preview the interaction when transforms or nested groups make the comparison ambiguous.

Report the affected frames, observable edits, likely design intent labeled as an inference, and any prototype effects. Group related layer edits into conceptual changes. Distinguish an example on one frame from a rule the user explicitly wants applied across the flow. Link the before and after evidence and note any missing coverage. Apply changes to Sketch or the app only when the user asks.
