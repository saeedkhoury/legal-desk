---
name: desk-glass
description: Review or specify Legal Desk web styling against the approved Liquid Glass Studio: CSS glass surfaces, Hebrew RTL type, accent and focus, contrast, reduced-effects fallbacks and 1280 × 720 fit. Web only, never iOS.
---

Read HANDOFF.md first, then AGENTS.md and the assigned member's file under docs/handoffs/. Use the confirmed owner and requested scope from the conversation or this input — $ARGUMENTS
Ask if ownership is unclear. Follow the repository session checks. This review returns findings in chat. Do not edit files, change Git state, send messages or assign commitments.

Read the "Current visual reference" section of docs/company/03-design/handoff.md, saeed-visual-spec.md in that folder (decisions D-1 to D-6 and §12) and docs/handoffs/saeed-prep.md section 1. Layout comes from the three original PNGs. Styling comes from docs/company/03-design/studio.html, a simulated prototype that must stay byte-identical (SHA-256 f443bc44bcb782f89597f0a2297fb14fbd53dae81fed5b25abcb7ca76df0a4f3 when last recorded; recompute before relying on it). Never use the retired editorial files or the original gallery frame as a styling source.

This is the web. Judge CSS (backdrop-filter, solid fallbacks, custom properties), not SwiftUI, UIKit or Apple material APIs. The project-local `liquid-glass-design` skill, if installed, targets iOS 26 (SwiftUI and UIKit). Use it for general principles only and never apply its APIs. Where it disagrees with Studio, Studio wins.

Check each of these and mark it approved, proposed or untested:
- Glass appears only on the sidebar, the question field and dialogs. Evidence and document panes stay opaque white. Text never sits on an unmeasured animated background.
- The three original layouts hold: pale sidebar on the right, the answer with a separate meeting, the split comparison, the Evidence Inspector on its own page.
- Accent: home `#0B54F0`, case screens `#004FBE`. This is a joint Saeed and Tamer decision. Do not settle it.
- Yellow marks only the selected evidence passage, one at a time. Status is never colour alone.
- Focus is a visible 3 px outline with offset. Flag any programmatic focus target without an indicator, and check that Escape returns focus to the control that opened the pane.
- Contrast is measured on the rendered surface, not only from declared colours. Body text 4.5:1, large text and non-text 3:1.
- Fallbacks for prefers-reduced-motion, prefers-reduced-transparency and prefers-contrast: more use solid `#F6F9FF`, a 1 px `#40526A` border and no blur. Studio has no forced-colors rule; report it as a gap.
- Hebrew first: Heebo is the intended face. Check which face actually draws the glyphs before claiming it. Dates, times and case ids such as A-101 are isolated so they read left to right inside RTL text.
- At 1280 × 720 the A-101 answer, signed citation and meeting are visible together without scrolling. Record the browser, the real viewport and the toolbar height.
- The product shows its real mode from the API. The prototype's sample badge and demo dialog stay outside the product.

Report each finding with evidence, reproduction steps, severity, expected result and owner. Saeed leads styling and Tamer leads behaviour and accessibility. Say plainly which checks need a browser you did not run. Do not edit studio.html or the PNGs.
