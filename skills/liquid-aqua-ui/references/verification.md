# Verifying Liquid Aqua

Run these checks before calling the material done. Report what passed, what failed, and what you could not check.

## Checklist

- [ ] Light and dark theme on every page that uses the material.
- [ ] Phone width (390px) and desktop width: no horizontal scroll, menus and tab bars fit.
- [ ] Content scrolled under the navigation bar is blurred to soft color, and the bar's labels stay readable.
- [ ] One `glass-gel` primary action per view; the current tab and page use `glass-selected`.
- [ ] Label contrast: white on gel at least 4.5:1 over the lightest background behind it; body text on `glass-sheet` at least 4.5:1; controls over imagery use a dark scope.
- [ ] Keyboard: every control has a visible focus ring over glass.
- [ ] Reduce Motion: no press swell, no sliding capsule, no throb.
- [ ] Reduce Transparency: solid surfaces, solid blue gel with readable labels, no refraction.
- [ ] Increase Contrast: opaque surfaces with solid outlines.
- [ ] A non-Chromium browser (Safari or Firefox): glass without refraction, nothing broken.
- [ ] Production build and the project's lint and type checks.

## Seeing glass when the machine reduces transparency

If the test browser reports `prefers-reduced-transparency: reduce` (macOS Reduce Transparency, or a browser that passes it through), the fallback is correct but hides the glass. To inspect the glass itself, patch the page for the test only. Never ship this.

```js
// Run in the page after load.
for (const sheet of document.styleSheets) {
  let rules
  try { rules = sheet.cssRules } catch { continue }
  for (let i = rules.length - 1; i >= 0; i--) {
    if (rules[i].conditionText?.includes('prefers-reduced-transparency')) sheet.deleteRule(i)
  }
}
const original = window.matchMedia.bind(window)
window.matchMedia = (q) => original(q.includes('prefers-reduced-transparency') ? 'not all' : q)

// Lenses checked support before the patch; nudge their size so they check again.
const lenses = [...document.querySelectorAll('[data-slot=glass-lens]')]
lenses.forEach((l) => (l.style.inset = '-2px'))
await new Promise((r) => setTimeout(r, 100))
lenses.forEach((l) => (l.style.inset = ''))
```

Hot module reload re-injects the stylesheet, so run the rule deletion again after editing CSS. Count `[data-refracting]` elements to confirm the lenses are active.

## Screenshot pitfalls

- Some automated full-resolution captures drop sticky or fixed layers once the page is scrolled, and can show a nav bar as missing or unblurred. Do not judge the nav from those. Keep the page at scroll 0 and shift the content up instead (`main.style.transform = 'translateY(-330px)'`), or use a live viewport capture.
- A capture taken right after a CSS edit can show the old styles. Re-apply any test patch and capture again.

## Comparing with references

To judge the material against reference images (for example Apple's HIG Materials figures), build a scratch page outside the project:

1. Show each reference at 1x point scale (an @2x image at half its pixel size), because blur radii are in points.
2. Place the implementation's glass over the same image in an area the reference shape does not cover, at a comparable size.
3. Load the project's compiled CSS and lens code into that page, so you test the shipped values.
4. Have an independent reviewer score against a fixed checklist written before the first round: luminance over dark and light, clear-glass translucency and lensing, rim and depth, controls in context, layer usage. Fix the checklist up front; open-ended scoring drifts between rounds.

Keep reference images in scratch space. Do not commit Apple's images to the project.
