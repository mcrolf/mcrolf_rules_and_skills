# Liquid Aqua specification

The values below match `assets/tailwind/liquid-aqua.css`. If the two disagree, the CSS file wins; update this document.

## Sources

- Apple Human Interface Guidelines, "Materials": Liquid Glass as a functional layer over content, the regular and clear variants, a 35% dimming layer behind clear glass over bright content, standard materials for the content layer.
- Mac OS X Aqua (10.0 to 10.4): gel capsules with a glossy top band and an inner bottom glow, the blue default button that throbs, pinstriped window backgrounds.

## Layers

| Layer | Purpose | Material |
| --- | --- | --- |
| Functional | Navigation and controls that float over content | Liquid Glass (`glass-chrome` and the lens) |
| Accent | The primary action and the current selection | Aqua gel (`glass-gel`, `glass-selected`) |
| Content | Cards, lists, panels, tags | Standard material (`glass-sheet`, `glass-token`) |

## Tokens

Light values sit on `:root`, dark values on `.dark`. Composite tokens (`--glass-rim-gradient`, `--glass-bevel`) are declared on both `:root` and `.dark`, so a dark subtree recomputes them.

### Content layer

| Token | Light | Dark | Role |
| --- | --- | --- | --- |
| `--glass` | `rgb(255 255 255 / 0.74)` | `rgb(18 15 36 / 0.74)` | Sheet fill; opaque enough for body text over a busy backdrop |
| `--glass-border` | `rgb(22 19 42 / 0.1)` | `rgb(161 192 203 / 0.16)` | Sheet and token outline |
| `--glass-highlight` | `rgb(255 255 255 / 0.9)` | `rgb(255 255 255 / 0.08)` | 1px inner top highlight |
| `--glass-shadow` | `0 1px 2px / 0.06, 0 12px 32px / 0.08` | `0 1px 2px / 0.3, 0 16px 40px / 0.35` | Sheet drop shadow |
| `--glass-stripe` | `rgb(22 19 42 / 0.05)` | `rgb(255 255 255 / 0.035)` | Pinstripe line, 1px every 3px |
| `--glass-sheen` | `rgb(255 255 255 / 0.28)` | `rgb(255 255 255 / 0.04)` | Top sheen, fades out over 3rem |

### Functional layer

| Token | Light | Dark | Role |
| --- | --- | --- | --- |
| `--glass-chrome` | `rgb(250 250 253 / 0.18)` | `rgb(17 18 34 / 0.62)` | Regular glass tint |
| `--glass-chrome-hover` | `rgb(255 255 255 / 0.4)` | `rgb(38 38 60 / 0.66)` | Hover tint |
| `--glass-clear` | `transparent` | `rgb(255 255 255 / 0.01)` | Clear variant tint |
| `--glass-dim` | `rgb(0 0 0 / 0.35)` | inherits | HIG dimming layer for clear glass |
| `--glass-gloss` | white 0.7 to 0.05 | white 0.2 to 0.01 | Aqua gloss band. Dark is softer so wide bars do not read as chrome |
| `--glass-glow` | `rgb(190 230 255 / 0.55)` | inherits | Inner bottom glow |
| `--glass-rim-strong` | white 1.0 | white 0.5 | Rim where it faces the light |
| `--glass-rim-soft` | `rgb(22 19 42 / 0.14)` | white 0.24 | Rim elsewhere |
| `--glass-glint` | white 0.85 | white 0.3 | Inner top-left bevel glint |
| `--glass-shade` | `rgb(22 19 42 / 0.07)` | black 0.18 | Shade low inside the slab |
| `--glass-inner-glow` | white 0.1 | white 0.03 | Soft inner fill light |
| `--glass-lift` | `0 1px 2px / 0.1, 0 4px 14px / 0.08` | `0 1px 3px / 0.3, 0 10px 28px / 0.35` | Drop shadow under controls |

### Gel

| Token | Value | Role |
| --- | --- | --- |
| `--glass-gel` | `rgb(0 96 205 / 0.88)` | Aqua blue tint. White text passes 4.5:1 over the light page |
| `--glass-gel-hover` | `rgb(0 96 205 / 0.96)` | Hover |
| `--glass-gel-solid` | `rgb(0 86 185)` | Fallback when transparency is off |
| `--glass-gel-foreground` | `#fff` | Label color on gel |
| `--glass-gel-glow` | `rgb(150 225 255 / 0.85)` | Brighter inner glow on gel |

### Per-element inputs

These are set on an element (usually by a variant class) and inherited by its lens:

| Input | Default | Clear variant |
| --- | --- | --- |
| `--glass-tint` | `--glass-chrome` | `--glass-clear` |
| `--glass-blur` | `22px` | `0.75px` |
| `--glass-contrast` | `0.9` | `1` |
| `--glass-brightness` | `1.08` | `1` |
| `--glass-saturate` | `1.3` | `1.15` |

`--glass-backdrop` is built from these on the element itself: `blur() contrast() brightness() saturate()`. Declaring it on `:root` would freeze the inputs at root values.

### Host tokens

`--card` and `--foreground` (fallbacks), `--radius-3xl` (sheet radius, default 1.5rem), `--ease-spring`. Use this spring:

```css
--ease-spring: linear(
  0, 0.009, 0.035 2.1%, 0.141, 0.281 6.7%, 0.723 12.9%, 0.938 16.7%, 1.017, 1.077, 1.121,
  1.149 24.3%, 1.159, 1.163, 1.161, 1.154 29.9%, 1.129 32.8%, 1.051 39.6%, 1.017 43.1%, 0.991,
  0.977 51%, 0.974 53.8%, 0.975 57.1%, 0.997 69.8%, 1.003 76.9%, 1.004 83.8%, 1
);
```

## Why regular glass keeps luminance

Apple's regular variant looks dark over dark content and milky over light content. A white tint cannot do that; it greys dark content. The recipe instead blurs heavily, flattens contrast to 0.9, lifts brightness to 1.08, and boosts saturation to 1.3, with a light tint. Over black the result stays near black; over sand it lifts toward cream. The theme tint then sets the overall key: a light veil in light mode, a dense navy in dark mode.

## Anatomy of a control

A refracting control is a `glass-chrome` element with a lens span as its first child.

| Part | Where | Paint |
| --- | --- | --- |
| Host | `.glass-chrome:has(> .glass-lens)` | Transparent, keeps only `--glass-lift`. Its own backdrop filter is removed, or it would become the lens's backdrop root |
| Lens body | `.glass-lens`, `position:absolute; inset:-1px; z-index:-1; border-radius:inherit` | Tint, bevel, inner bottom glow, backdrop filter |
| Rim | `.glass-lens::before` | 1px ring of `--glass-rim-gradient`, masked with `mask-composite: exclude` so it never tints the face |
| Gloss | `.glass-lens::after` | Top 46%, inset 0.45rem from the sides, rounded top and softened bottom, `--glass-gloss` |
| Label | The host's own content | Sits above the lens (the host is `isolation: isolate`) |

The rim gradient is a conic gradient: brightest at 315 degrees (top-left, facing the light), a lesser catch at 135 degrees (bottom-right), soft elsewhere. Do not paint rainbow hues in the rim; color fringing comes from the refraction itself.

Without a lens, `glass-chrome` paints the same tint, a 1px `--glass-rim-soft` border, the bevel, and the lift on the element itself.

## Variants

| Class | Effect |
| --- | --- |
| `glass-chrome` | Regular Liquid Glass |
| `glass-chrome-clear` | Clear glass: transparent tint, 0.75px blur, neutral contrast and brightness, no inner fill light |
| `glass-dim` | Sets the tint to the 35% dimming layer. Combine with clear glass over bright imagery |
| `glass-gel` | Aqua blue tint, brighter inner glow, stronger gloss, white label with a soft dark text shadow, slow throb |
| `glass-selected` | Blue gel capsule with gloss and glow, white label. For the active tab capsule and the current page in navigation |
| `glass-sheet` | Standard material, 24px radius, pinstripe and sheen |
| `glass-token` | Standard material capsule with gel gloss, for tags |

## States

| State | Behavior |
| --- | --- |
| Hover | Regular glass: tint goes to `--glass-chrome-hover`. Gel: `--glass-gel-hover` |
| Press | Scale to 1.06 in 150ms, spring back over 500ms on `--ease-spring`. No scale under Reduce Motion |
| Focus | The project's visible focus ring. The material never hides it |
| Disabled | 50% opacity, no pointer events, no throb |
| Selected | `glass-selected` capsule with a white label |

## Motion

- Press swell on buttons, as above.
- Tab selection: the `glass-selected` capsule slides to the active tab with `transform` and `width` over 600ms on `--ease-spring`. Its position comes from CSS variables (`--indicator-x`, `--indicator-width`) written by a MutationObserver and ResizeObserver, so moving it re-renders nothing.
- Throb: `glass-gel` controls pulse a blue outer glow, 1.8s alternate, only under `prefers-reduced-motion: no-preference`.

## Refraction

Chromium applies SVG filters inside `backdrop-filter`. The lens builds one filter per control, sized to that control.

### Displacement map

For each pixel of the control's border box:

1. Compute the signed distance `d` to a rounded rectangle (negative inside) and the outward normal `n`.
2. Depth `t = -d / bezel` for pixels within the bezel, where `bezel` defaults to `clamp(5px, 0.16 × short side, 16px)`.
3. Bend `b = (1 - t)^2.4`: steep at the edge, zero where the glass turns flat.
4. Encode the sampling offset against the normal: `R = 128 - n.x × b × 127`, `G = 128 - n.y × b × 127`, `B = 128`, `A = 255`.

The map is drawn on a canvas and passed as a data URL to `feImage`. `feDisplacementMap` with `scale = bezel × 3` moves the edge by about `1.5 × bezel` pixels, pulling the backdrop in from inside the shape the way a thick convex lens does.

### Filter pipeline

```text
SourceGraphic (the backdrop)
  -> feGaussianBlur (stdDeviation = --glass-blur)
  -> feComponentTransfer, linear: slope = contrast × brightness,
     intercept = (0.5 - 0.5 × contrast) × brightness
  -> feColorMatrix saturate (--glass-saturate)          = "backdrop"
feImage (the displacement map)                          = "lens-map"
for red, green, blue with spread 1, 1.1, 1.2:
  feDisplacementMap(backdrop, lens-map, scale × spread)
  -> feColorMatrix keeping only that channel
feBlend screen(red, green) -> feBlend screen(that, blue)
```

The per-channel spread is the chromatic dispersion: color fringes appear where colored content is bent at the rim. The filter uses `filterUnits="userSpaceOnUse"`, `x=0 y=0 width height` equal to the map size, and `color-interpolation-filters="sRGB"` so map values are not linearized.

The CSS then sets `backdrop-filter: var(--glass-lens-filter)` on `.glass-lens[data-refracting]`, with `--glass-lens-filter: url(#id)` set inline.

### Chromium pitfalls (verified)

1. **CSS functions after `url()` are dropped.** `backdrop-filter: url(#lens) blur(22px)` applies the lens and silently drops the blur on wide or scrolled layers.
2. **CSS functions before `url()` can stop the layer painting.** `backdrop-filter: blur(22px) url(#lens)` made a sticky navigation bar disappear. Do all blur and color work inside the SVG filter and use `url()` alone.
3. **`edgeMode="duplicate"` on the blur kills the displacement.** Leave `edgeMode` unset.
4. **Backdrop roots.** An ancestor with `backdrop-filter`, `filter`, `opacity < 1`, `mask`, `clip-path`, or `mix-blend-mode` becomes the backdrop root; a lens inside it only sees that ancestor's content. This is why the host drops its own backdrop filter when a lens is present, and why lenses inside `glass-sheet` lose their backdrop.
5. **Measure with `offsetWidth` and `offsetHeight`.** They include the lens's 1px overhang and ignore the press transform. `contentRect` from a ResizeObserver is 2px short.

### Support detection

Refraction turns on only when `navigator.userAgentData.brands` includes Chromium and `prefers-reduced-transparency` is not `reduce`. `CSS.supports('backdrop-filter', 'url(#x)')` reports true in browsers that do not apply SVG backdrop filters, so it cannot be used. The lens re-checks on resize and when the transparency preference changes.

## Accessibility

| Condition | Treatment |
| --- | --- |
| `prefers-reduced-transparency: reduce` | Surfaces use `--card`, no blur, no stripes; gel and selection use `--glass-gel-solid`; no refraction |
| `prefers-contrast: more` | Opaque surfaces with a solid `--foreground` rim; solid gel; outlined selection |
| `prefers-reduced-motion: reduce` | No press scale, no sliding capsule transition, no throb |
| No `backdrop-filter` | Solid `--card` surfaces, solid gel |
| Label contrast | Body text sits on `glass-sheet` (0.74 opacity) to stay readable over imagery. White on gel passes 4.5:1. Controls over imagery use a dark scope for light labels |
| Duplicate announcements | The lens and its SVG are `aria-hidden`. Decorative pseudo-elements carry no text |

## Performance

- A lens costs a canvas map (one pass over width × height pixels) on every resize, and a multi-pass filter on every frame its backdrop changes. Keep lenses to navigation, tab bars, and a few buttons per view.
- An animated backdrop (a drifting photo, a starfield) repaints every lens on every frame. Test scrolling and idle CPU on a mid-range laptop.
- Sheets use plain CSS blur, which is cheaper. Rows inside a sheet should not have their own backdrop filter.
