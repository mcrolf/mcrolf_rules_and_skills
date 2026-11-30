# Color combinations in practice

Read relevant sections only. This working interpretation of Sanzo Wada's *A Dictionary of Color Combinations* (1933 to 1934, reissued by Seigensha) uses a public dataset of its palettes, not the book's full text. The figures below were measured from that dataset.

## When to use it

- A product has no palette, a palette needs another color, or a reviewer asks why colors clash. An existing brand or token set comes first; use the book to extend it, not replace it.
- Treat a combination as a tested starting point. It does not assign roles, meet contrast, or supply UI states; the sections below do that.

## What the book contains

- 348 combinations: 120 of two colors, 120 of three, 108 of four. They draw on 159 named colors in six swatch chapters.
- Black is the most reused color (23 combinations), followed by Raw Sienna and Pale Lemon Yellow (19 each). Dark and pale anchors carry many palettes.
- Screen values are converted from printed CMYK, so hex codes approximate the plates. Tune them on screen before committing.

## Patterns worth copying

- **One vivid color at most.** 84% of combinations have no more than one high-chroma color (CIELAB chroma above 50); 34% have none, and only 4 are vivid throughout. Give saturation to a single accent role.
- **Value contrast and hue contrast are separate choices.** 47% span 40 or more L* between lightest and darkest, while 20% stay within 20 L*. Close-valued combinations suit surfaces, illustration, and decoration, not text.
- **Both related and distant hues work.** Of the 316 combinations with two or more chromatic colors, 21% keep them within 60 degrees of hue and 51% pair hues at least 120 degrees apart. Distant hues usually stay muted or differ strongly in value.
- **Small sets.** Two to four colors cover a whole palette. Derive UI scales from them instead of adding unrelated hues.

## Turn a combination into a UI palette

1. Pick a three- or four-color combination when the UI needs separate ground, ink, and accent roles; a two-color one usually needs a neutral added. Choose by the product's audience and content, and state the reason in the design direction.
2. Assign roles: the lightest or darkest becomes the surface, the opposite extreme becomes text, the vivid color becomes the primary action or key data accent, and the rest support (secondary surfaces, borders, illustration).
3. Build scales in a perceptual space such as OKLCH: keep each hue, vary lightness and chroma for hover, pressed, selected, disabled, and subtle backgrounds. Tint neutrals slightly toward the palette's hue.
4. Keep proportions uneven: surfaces dominate, supporting colors fill structure, the accent stays sparing so it still marks the primary action.
5. Map semantic states (error, warning, success) to the nearest palette hue only when it stays recognizable; otherwise add a conventional state color adjusted to the palette's lightness and chroma.
6. Build dark mode as its own role mapping and check it separately. Inverting lightness alone often breaks the value structure.

## Accessibility checks

- Only 39% of combinations contain any pair reaching **4.5:1**, and only 23% of two-color combinations do. Never assume a book pairing is legible.
- Adjust lightness, not hue, until text reaches 4.5:1 (3:1 for large text) and essential UI boundaries and focus indicators reach 3:1 against adjacent colors. Follow [accessibility.md](accessibility.md) for measurement and evidence.
- Do not carry meaning by hue alone; add text, icons, or patterns. For charts and status sets, check that categories stay distinct under common color-vision deficiencies.

## Looking up combinations

- Interactive browser: [sanzo-wada.dmbk.io](https://sanzo-wada.dmbk.io/).
- Dataset: [`colors.json`](https://raw.githubusercontent.com/mattdesl/dictionary-of-colour-combinations/master/colors.json) (MIT). Each color lists `name`, `hex`, `rgb`, `lab`, `cmyk`, and the `combinations` (1 to 348) it belongs to.
- List every combination with jq:

  ```sh
  jq -r '[to_entries[] | .value as $c | $c.combinations[] | {id: ., name: $c.name, hex: $c.hex}]
    | group_by(.id)[] | "\(.[0].id): " + (map("\(.hex) \(.name)") | join(", "))' colors.json
  ```

- Without network access, apply the patterns above and say the palette was not taken from the book.

Sources: [Seigensha edition](https://www.seigensha.com/en/), [dataset and provenance](https://github.com/mattdesl/dictionary-of-colour-combinations), [interactive version source](https://github.com/dblodorn/sanzo-wada).
