# Saeed Khoury · Visual design, retrieval and backend

[Shared workflow](../../HANDOFF.md) · [Team plan §5.1](../company/02-team-plan.md) · [Design](../company/03-design/handoff.md)

**Current task · S6 / T-05 · T2 reviewed. Design approved. Waiting for L0.** You and Tamer co-own UI/UX. Lead the visual choices and eventual CSS implementation. Keep the backend and Evidence Inspector responsibilities.

## Do now

1. Use [the six approved decisions](../company/03-design/saeed-visual-spec.md). Confirm the §5 check with Tamer before T1.
2. Reconcile Lozan’s personally verified source table with the two public questions in [the working draft](spec-draft.md).
3. Collect hours and freeze responses. Keep T-42 and T-43 until transfers are agreed. Confirm one submission sender.
4. After L0 verification, prepare S1 / T-01. Cover the user, problem, scope, exclusions, flows, all seven inputs and observable results, including verified public questions. Have Lozan review the exact draft. Check the staged filenames before a separately authorized one-file commit. Give Lozan the verified commit ID for L1.

## Next assignments in dependency order

- S2 / T-04 after L1 · Scaffold, setup and start commands, API examples, CI and secret checks. Give Lozan the API stub and Tamer the example responses.
- S6 / T-60 after S2 and T2 · Implement the approved local fonts, visual tokens and RTL layout CSS. Hand Tamer the stylesheet paths and example markup for T3. Lozan reviews this contribution.
- S3 / T-10–12 after corpus and scaffold · Ingest case passages and verify case filtering before retrieval. Use Lozan’s T-51 set to evaluate retrieval.
- S4 / T-40–43 · Resolve explicit amendments, validate citations, provide Evidence-Only responses and expose the API. Coordinate the early stub with L3b. Require the first harness to verify AT-1–5 before closing.
- S5 / T-64 after T-61 · Check that the inspector shows exactly the model-bound passages. Demonstrate DS-3, then reset the fixture. Prepare the release bundle before Tamer’s T5.

## Work log · newest first

**19 December 2026 · S6 / T-05 · Design approved.** Saeed approved the revised design after T2 and requested publication on main. The visual specification, design handoff and draft scenarios include the three-source answer, Inspector states, focus and case-switch requirements. Checked the three original image fingerprints, planning hashes and documentation links. Browser checks await implementation. Next, Lozan supplies verified L0 passages, access dates and reuse notes. Saeed reconciles AT-6 and AT-7 before the separate S1 commit.

**19 December 2026 · S6 / T-05 · Ready for review, local only.** Reconciled Tamer’s report on 51bd681 with the original screens, page 2 of the course brief and architecture §4.1. Updated the visual spec, handoff, draft scenarios and shared status. Checked contrast arithmetic and Inspector row counts. No application, browser-layout or provisional-corpus test is claimed. Saeed reviews the six defaults. Lozan supplies verified L0 evidence before S1. Tamer checks draft-only numbering before T1.

**19 December · Saeed's agent · S6 / T-05 · ready for review (design approval not given or recorded)**
- **What changed and why.** Added [saeed-visual-spec.md](../company/03-design/saeed-visual-spec.md), a docs-only visual spec built on the exact three original screens and not on the retired editorial assets. It records reference dimensions and proportions, type scale, spacing, colours, RTL and numeric alignment, component states, the separate Evidence Inspector with a Hebrew layout sketch, and a 1280×720 / 1440×900 acceptance checklist. Every value is labelled measured, derived, estimated or proposed. Key findings: each reference is a 1440×900 design drawn at ×1.10; the references are larger than the handoff's 32/20/16 type proposal (answer ≈ 32 px, date ≈ 43 px); the measured placeholder grey is 3.97:1 and fails AA; the references drift between screens (sidebar edge, top bar, chevrons, icons). Files: that spec, this page and `CHANGELOG.md`.
- **Verification.** Pixel measurements and contrast ratios were computed with a script over the three PNGs. The four hash-bound files still match `BUILD-STATE.md`. No root `spec.md` or `plan.md` exists. **Untested:** nothing is built, so there is no overlay against the PNGs. Type sizes and the sidebar radius are estimates (±15 %). The Inspector layout, all hover, focus and error states, and the B-202, Evidence-Only and public views are proposals with no reference screen.
- **Delivery.** Pushed to `main` at Saeed's explicit instruction, as one commit of exactly these three files. The retired editorial mockups, CSS, fonts and review screenshots stay local and untracked. No approval is recorded for Tamer or Lozan.
- **Blocker.** None for the spec. S1 still waits on Saeed's design decision and Lozan's verified L0 sources. Decisions D-1 to D-6 in the spec are open.
- **Next.** Saeed: read the spec, then decide D-1 to D-6 and say plainly if you approve the design. Tamer: continue T2 and review sections 6 and 7 of the spec (states and Inspector). Lozan: continue L0 per [lozan.md](lozan.md). After the design decision and L0, Saeed starts S1.

**19 December · S6 / T-05 · GitHub review** — Prepared the review branch with original screens, draft specification, engineering documents and separate agent prompts. Excluded retired mockups and private course material. Verify the remote checkout before distribution. Next, Tamer returns T2 and Lozan returns L0 with the reviewed commit. Saeed reconciles findings before S1.

**19 December · S6 / T-05 · Review 04** — Sent Claude the three exact screen paths and ownership split. Claude confirmed the original references and flagged the illustrative clause and missing inspector. Recorded design defaults, updated the S1 draft and prepared [Tamer’s](../../Tamer.txt) and [Lozan’s](../../Lozan.txt) prompts. Verified write permissions for all three through GitHub. Local handoff only. No implementation checks. Next, collect T2 and L0 reports and resolve findings before finalizing S1.

**19 December · S6 / T-05 · Review 03** — Restored the three original images, gallery and design guide. Updated agent instructions and prepared the review checklist and draft specification. Checked the original question view against Saeed’s screenshot. The images do not test application behavior. Local review only. Next, Saeed and Tamer decide the four visual and interaction questions while Lozan verifies L0. S1 awaits both. All earlier design measurements and next steps below refer to a retired concept.

### Historical entries

**19 December · Saeed's agent · S6 / T-05 · ready for review (design approval not given or recorded)**
- **What changed and why.** Revised `01-ask.html` to put the compact question, the 44 px cited 45-day answer and the separate meeting time ("12.05.2030 בשעה 10:00") on the first screen, with the detailed comparison below and the full inspector kept on its own page. Raw status codes moved into a collapsed "פרטים טכניים" block (and, with Hebrew first, onto the Evidence page); chunk ids left the rail. Labels are descriptive Hebrew. Yellow is now used only for the selected passage: four hover rules and the text selection were changed in `css/`. Every mockup carries a "תצוגה לדוגמה" strip and the meeting has a "נתון לדוגמה" tag. Files: `03-design/01-ask.html`, `02-evidence.html`, `03-states.html`, `css/components.css`, `css/base.css`, `css/tokens.css` (comment), `handoff.md`, `review/*.png`, plus this page and `CHANGELOG.md`.
- **Verification.** Rendered in headless Chrome and measured element positions at 1280×720 and 1440×900: answer ends at 515, citation 478–506, meeting band ends at 691 (date and time end at 635), comparison starts at 739; no horizontal overflow at 1280, 1440 or 1920 on all three pages. Real Tab, Enter, Space and Escape presses in Chrome: focus order, visible ring, citation opens the right source, one yellow highlight, Escape returns focus to the toggle. Four hash-bound files unchanged. **Untested:** a real 1280×720 *screen* (the viewport is about 600 px once the toolbar is counted), Lighthouse, screen reader, keyboard walk of the Evidence and States pages, and the Impeccable detector after this revision.
- **Delivery.** Local only. Nothing staged, committed, pushed or published. I did not record any approval, and I spoke for neither Tamer nor Lozan; their pages still read "starting position".
- **Blocker.** None for the design pass. S1 waits on your design decision and on Lozan's verified L0 sources. Whether to move T-42 and T-43 and the team's hours are still unconfirmed.
- **Next.** Saeed: open `review/01-ask-1280x720.png`, then `01-ask-1440x900.png`, and decide the four questions at the end of the [design handoff](../company/03-design/handoff.md). Say plainly if you approve, and the approval gets recorded then. Tamer: keyboard, state and corpus review per [tamer.md](tamer.md), plus the five accessibility findings in the handoff. Lozan: L0 source sheet per [lozan.md](lozan.md). After the design decision and L0, Saeed starts S1.

**19 December · Starting position** — Static examples exist. No design approval, verified source handoff or S1 commit recorded here. Next action is the projector check. Use the [closing template](../../HANDOFF.md) for each new entry.
