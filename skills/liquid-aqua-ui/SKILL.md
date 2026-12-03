---
name: liquid-aqua-ui
description: >-
  Applies the Liquid Aqua UI material to a web project: Apple's Liquid Glass
  (HIG "Materials") for navigation and controls, with Mac OS X Aqua's blue gel
  tint, top gloss, bottom glow, and pinstriped content sheets. Ships drop-in
  CSS (Tailwind v4 or plain), a lens refraction component for React or plain
  JavaScript, the full specification, accessibility fallbacks, and a
  verification procedure. Use when the user asks for liquid-aqua-ui, Liquid
  Aqua, a Liquid Glass or Aqua style UI, Apple-style glass materials, or to
  restyle navigation, buttons, tabs, badges, or cards as liquid glass.
---

# Liquid Aqua UI

Liquid Aqua is a two-layer material system for web interfaces. Navigation and controls are Liquid Glass: blurred, luminance-keeping glass with a hairline specular rim and, in Chromium, real edge refraction. Aqua contributes the blue gel tint for the primary action and the current selection, a gloss band across the top of each control, a glow inside the bottom edge, and a faint pinstripe on content sheets.

Read [specification.md](references/specification.md) before changing any value. Read [react-tailwind.md](references/react-tailwind.md) when the project uses React. Run [verification.md](references/verification.md) before calling the work done.

## The two layers

| Layer | What uses it | Class | Look |
| --- | --- | --- | --- |
| Functional | Navigation bars, toolbars, buttons, tab bars, segmented controls | `glass-chrome` plus a lens child | Regular Liquid Glass: heavy blur, luminance kept from the backdrop, rim, gloss, glow |
| Functional, over media | Controls on photos or video | `glass-chrome glass-chrome-clear`, add `glass-dim` over bright imagery | Clear glass: no fill, almost no blur, refraction at the rim |
| Accent | The primary action, the current tab or page | `glass-gel` on a control, `glass-selected` on a selection capsule | Translucent Aqua blue with white label, gloss, inner glow; the primary action throbs slowly |
| Content | Cards, lists, panels | `glass-sheet` | Thicker frosted standard material, faint pinstripe, top sheen |
| Content, small | Tags, counts, technology tokens | `glass-token` | Standard material capsule with gel gloss |

Liquid Glass stays out of the content layer. Content gets the standard material. This follows Apple's HIG and keeps body text readable.

## Files

| Asset | Use |
| --- | --- |
| `assets/tailwind/liquid-aqua.css` | Source of truth. Tokens, utilities, lens styles, motion, fallbacks. For Tailwind v4 projects |
| `assets/css/liquid-aqua.css` | The same file with each `@utility` as a plain class, for projects without Tailwind |
| `assets/react/liquid-glass.ts` | Lens map generation, optics, browser support check |
| `assets/react/glass-lens.tsx` | `<GlassLens />`, the refracting layer for React |
| `assets/vanilla/glass-lens.js` | `attachGlassLens(element)`, the same lens without a framework |

Copy these files into the project. Do not rewrite them from memory; the values are tuned, and the filter pipeline works around Chromium bugs that are easy to reintroduce.

## Apply it to a project

1. **Read the project first.** Find the framework, the CSS pipeline, how the dark theme is selected (`.dark` class, `[data-theme]`, or only `prefers-color-scheme`), the existing color tokens, and the component library. Follow the project's own naming. If the `frontend-design` skill is available, apply its accessibility and design checks too.
2. **Inventory surfaces and assign layers.** List every navigation bar, toolbar, button, tab set, card, list, and tag. Put each in one row of the layer table above. Keep `glass-gel` to one primary action per view, plus selection capsules.
3. **Install the CSS.** Tailwind v4: copy `assets/tailwind/liquid-aqua.css` into the styles folder and `@import` it right after Tailwind. Otherwise copy `assets/css/liquid-aqua.css` and load it after the base styles.
   - If dark mode is not a `.dark` class, rewrite the `.dark` selectors to the project's selector. If dark mode is media-only, wrap the `.dark` token block in `@media (prefers-color-scheme: dark) { :root { ... } }` and keep the `.dark` selector for dark scopes over imagery.
   - Provide host tokens or accept the fallbacks: `--card`, `--foreground`, `--radius-3xl`, `--ease-spring`. Use a `linear()` spring for `--ease-spring` (see the specification).
   - Leave `--glass-gel` as Aqua blue unless the user asks for the brand color. If you change it, recheck white-label contrast at 4.5:1 over the lightest page background.
4. **Add the lens.** Each refracting control needs a lens layer as its first child, and the control needs `glass-chrome relative isolate`.
   - React: copy `liquid-glass.ts` and `glass-lens.tsx`, fix the import path, and render `<GlassLens />` inside the control.
   - Anything else: `import { attachGlassLens } from './glass-lens.js'` and call it once per control; keep the returned function to detach.
   - Without the lens, `glass-chrome` still renders correctly as blurred glass. The lens adds the rim, gloss, glow, and refraction.
5. **Wire the primitives.** Give the button component `glass` and `glass-prominent` variants, the tab list a `glass` variant with a sliding `glass-selected` capsule, badges a `glass-token` variant, and cards the `glass-sheet` class. Mark the current page in navigation with `glass-selected`. The React and shadcn/ui wiring is in [react-tailwind.md](references/react-tailwind.md).
6. **Scope dark glass over imagery.** Put the `dark` class (or the project's dark selector) on a photo or video container, so controls on it take dark glass in either theme.
7. **Verify** with [verification.md](references/verification.md): both themes, phone width, Reduce Transparency, Increase Contrast, Reduce Motion, a non-Chromium browser, label contrast, and a production build.

## Rules

- Liquid Glass belongs to the functional layer. Cards, lists, and long text use `glass-sheet`.
- A lens inside a `glass-sheet` cannot refract: the sheet's blur is the backdrop root. The CSS drops the lens backdrop there and keeps tint, rim, and gloss. Do not fight this with z-index or portals.
- When refraction is on, the SVG filter does the blur and color work. Never combine CSS filter functions with the `url()` in `backdrop-filter`, and never set `edgeMode` on the filter's blur. The specification explains both Chromium failures.
- Keep every fallback: no backdrop support, Reduce Transparency, Increase Contrast, Reduce Motion. The gel switches to solid blue in those modes so white labels stay readable.
- Keep lenses to a handful of controls per view. Each lens holds a canvas-generated map and a multi-pass filter. Do not put lenses on list rows or large panels.
- Aqua here is a visual homage. Do not use Apple logos, product names, or trademarked artwork in the interface.

## Browser support

| Browser | Result |
| --- | --- |
| Chromium (Chrome, Edge, Arc, Electron) | Full material with edge refraction and color fringing |
| Safari, Firefox | Full material without refraction: blur, tint, rim, gloss, glow |
| No `backdrop-filter` | Solid surfaces, gel stays blue |

## References

- [specification.md](references/specification.md): tokens and values, anatomy, variants, states, motion, the refraction algorithm and filter pipeline, browser pitfalls, accessibility, performance.
- [react-tailwind.md](references/react-tailwind.md): Button, Tabs, Badge, Card, and navigation wiring for React with Tailwind v4 and shadcn/ui.
- [verification.md](references/verification.md): how to test the material, including screenshots under Reduce Transparency and capture pitfalls.
