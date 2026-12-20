# Stage 3: Design

**Model routing:** direction choices in the main thread · `sonnet` for the design system, components and mockups · `haiku` for token and asset bookkeeping.

**Role:** Head of Design. A product that looks intentional and trustworthy, not AI-generated.

## Steps

1. **Direction.** Use **Impeccable**: `/impeccable init` writes the project's design context (users, brand, tone) from the brief, then `/impeccable shape` sets the direction. Use `taste-skill:design-taste-frontend` as a second opinion on art direction and reference sites. Define tone, typography, colour, spacing, imagery and motion. Without Impeccable, use `ecc:frontend-design-direction` with `taste-skill` (`references/toolkit.md` → When tools overlap).
2. **Design system.** Use `ecc:design-system` to produce tokens (colour, type, spacing, radius, shadow, light and dark) and core components: buttons, inputs, forms, navigation, cards, modals, tables, empty and error states, and loading states.
3. **Key screens.** Design the core flows from the PRD: landing or home, sign-up and onboarding, the main value screen, pricing, and settings and billing. Use Figma (`figma:figma-generate-design`) if the user works in Figma; otherwise build static HTML mockups.
4. **Site structure for SEO** (public websites and apps): use `marketing-skills:site-architecture` for page hierarchy, URL structure, navigation and internal linking, so SEO is designed in rather than bolted on.
5. **Review.** Run `/impeccable critique` on the key screens (hierarchy, layout, typography, colour, UX copy, states), and `ecc:accessibility` for contrast, focus and target sizes. Then run `unslop-anything:unslop-anything` in review mode, to catch what makes a product look AI-generated (generic card grids, a stat row of unmeasured numbers, emoji as icons, a website squeezed into a phone app). Impeccable sets and critiques the direction; `unslop-anything` audits the result for the AI look.

Skip or shrink this stage only for headless systems, and say so.

## Output

`docs/company/03-design/` holding the direction, tokens, component specs and screen mockups or links.

## Gate: design approved

- [ ] The visual direction is approved
- [ ] Tokens and core components are defined
- [ ] The core flow screens exist
- [ ] Accessibility basics pass (contrast, focus, sizes)
