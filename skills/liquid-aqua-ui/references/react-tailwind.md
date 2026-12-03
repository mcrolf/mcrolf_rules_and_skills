# React, Tailwind v4, and shadcn/ui wiring

These excerpts come from a working site. They assume shadcn/ui components (`cva`, `cn`, Radix `Slot` and `Tabs` from the `radix-ui` package) and Tailwind v4. Adapt names to the project; keep the behavior.

## Setup

```css
/* index.css */
@import "tailwindcss";
@import "./styles/liquid-aqua.css"; /* assets/tailwind/liquid-aqua.css */

@theme {
  --ease-spring: linear(/* the spring from specification.md */);
}
```

Copy `assets/react/liquid-glass.ts` to `src/lib/` and `assets/react/glass-lens.tsx` to `src/components/ui/`, then fix the import path in `glass-lens.tsx`.

Rules written outside Tailwind's layers (`.glass-lens`, the `:has()` rule, fallbacks) beat Tailwind utilities regardless of specificity. Utilities marked `!` (important) beat them back. Use that knowingly.

## Button

Add two variants and two sizes. The lens goes after the children through `Slot.Slottable`, so `asChild` links get it too.

```tsx
const glassButtonClassName =
  "glass-chrome relative isolate rounded-full! transition-[transform,color] duration-500 ease-spring active:scale-[1.06] active:duration-150 motion-reduce:transition-none motion-reduce:active:scale-100"

// inside cva variants.variant
glass: cn(glassButtonClassName, "text-foreground hover:[--glass-tint:var(--glass-chrome-hover)]"),
"glass-prominent": cn(glassButtonClassName, "glass-gel hover:[--glass-tint:var(--glass-gel-hover)]"),

// inside cva variants.size
pill: "h-11 px-5 font-semibold has-[>svg]:px-4",
"icon-pill": "size-11 [&_svg:not([class*='size-'])]:size-5",
```

```tsx
function Button({ className, variant = "default", size = "default", asChild = false, children, ...props }) {
  const Comp = asChild ? Slot.Root : "button"
  const isGlass = variant === "glass" || variant === "glass-prominent"

  return (
    <Comp
      data-slot="button"
      data-variant={variant}
      data-size={size}
      className={cn(buttonVariants({ variant, size, className }))}
      {...props}
    >
      <Slot.Slottable>{children}</Slot.Slottable>
      {isGlass && <GlassLens />}
    </Comp>
  )
}
```

`rounded-full!` is important because size variants set their own radius after the variant classes. A link styled as a button:

```tsx
<Button asChild variant="glass-prominent" size="pill">
  <NavLink to="/projects">
    View projects
    <ArrowRight aria-hidden="true" />
  </NavLink>
</Button>
```

Clear glass over a photo: `<Button variant="glass" size="icon-pill" className="glass-chrome-clear" aria-label="Share">`. Add `glass-dim` when the imagery is bright.

## Tabs

A `glass` list variant with its own lens and a selection capsule that slides between tabs.

```tsx
// tabsListVariants.variants.variant
glass: "glass-chrome relative isolate h-11! rounded-full p-1 group-data-[orientation=vertical]/tabs:hidden",
```

```tsx
function TabsList({ className, variant = "default", children, ref, ...props }) {
  const listRef = useRef<HTMLDivElement>(null)
  useSelectionIndicator(listRef, variant === "glass")

  const setRefs = (node: HTMLDivElement | null) => {
    listRef.current = node
    if (typeof ref === "function") ref(node)
    else if (ref) ref.current = node
  }

  return (
    <TabsPrimitive.List ref={setRefs} data-slot="tabs-list" data-variant={variant}
      className={cn(tabsListVariants({ variant }), className)} {...props}>
      {variant === "glass" && (
        <>
          <GlassLens />
          <span aria-hidden="true" data-slot="tabs-indicator" className="tabs-glass-indicator glass-selected" />
        </>
      )}
      {children}
    </TabsPrimitive.List>
  )
}

/** Writes the active tab's position to CSS variables; moving the capsule re-renders nothing. */
function useSelectionIndicator(listRef: React.RefObject<HTMLDivElement | null>, enabled: boolean) {
  useEffect(() => {
    const list = listRef.current
    if (!enabled || !list) return

    const placeIndicator = () => {
      const activeTab = list.querySelector<HTMLElement>('[role="tab"][data-state="active"]')
      if (!activeTab) {
        list.removeAttribute("data-has-selection")
        return
      }
      list.style.setProperty("--indicator-x", `${activeTab.offsetLeft}px`)
      list.style.setProperty("--indicator-width", `${activeTab.offsetWidth}px`)
      list.setAttribute("data-has-selection", "")
    }

    placeIndicator()
    const selectionObserver = new MutationObserver(placeIndicator)
    selectionObserver.observe(list, { subtree: true, attributeFilter: ["data-state"] })
    const sizeObserver = new ResizeObserver(placeIndicator)
    sizeObserver.observe(list)
    return () => {
      selectionObserver.disconnect()
      sizeObserver.disconnect()
    }
  }, [listRef, enabled])
}
```

Triggers inside a glass list need capsule shape and no fill of their own when active (the capsule shows the selection):

```text
group-data-[variant=glass]/tabs-list:h-full group-data-[variant=glass]/tabs-list:rounded-full
group-data-[variant=glass]/tabs-list:px-4 group-data-[variant=glass]/tabs-list:text-foreground/70
group-data-[variant=glass]/tabs-list:data-[state=active]:bg-transparent!
group-data-[variant=glass]/tabs-list:data-[state=active]:shadow-none
group-data-[variant=glass]/tabs-list:data-[state=active]:border-transparent!
```

The active label color comes from the CSS (`--glass-gel-foreground`), which beats shadcn's `dark:` text utilities.

## Badge

Badges are content, so they use the standard material:

```tsx
glass: "glass-token text-foreground [a&]:hover:border-primary [a&]:hover:text-primary",
```

A linked tag: `<Badge asChild variant="glass" className="h-9 px-3.5 text-sm"><a href={url}>React</a></Badge>`.

## Card

Replace the card's background, border, radius, and shadow with the standard material:

```tsx
className={cn("glass-sheet text-card-foreground flex flex-col gap-6 py-6", className)}
```

Lists and panels that are not `Card` take `glass-sheet` directly. Rows inside a sheet stay flush so the sheet clips their hover fill.

## Navigation bar

```tsx
<nav aria-label="Main">
  <div className="glass-chrome relative isolate flex h-14 items-center gap-1 rounded-full p-2">
    <GlassLens />
    {/* brand link, then items */}
    <NavLink
      to={item.to}
      className={({ isActive }) =>
        cn(
          "focus-ring inline-flex h-10 items-center rounded-full px-4 text-sm font-medium transition-colors",
          isActive ? "glass-selected" : "text-foreground/80 hover:bg-row-hover hover:text-foreground",
        )
      }
    >
      {item.label}
    </NavLink>
  </div>
</nav>
```

A dropdown or mobile menu panel uses `glass-chrome rounded-3xl` without a lens; its current item also takes `glass-selected`.

## Controls over imagery

```tsx
<div className="dark relative overflow-hidden rounded-3xl bg-[url(/photo.jpg)] bg-cover p-6">
  <Button variant="glass-prominent" size="pill">Play</Button>
  <Button variant="glass" size="pill" className="glass-chrome-clear glass-dim">Pause</Button>
  <Button variant="glass" size="pill">Details</Button>
</div>
```

The `dark` class scopes dark glass and light labels to the photo in either theme. The composite tokens are declared on `.dark` elements for this reason.

## GlassLens contract

- Render it as the first child of a `glass-chrome relative isolate` element.
- It renders a `span.glass-lens` that always carries the material. In Chromium it adds an inline SVG filter and `data-refracting`.
- It measures itself with a ResizeObserver, reads `--glass-blur`, `--glass-contrast`, `--glass-brightness`, and `--glass-saturate` from its computed style, and rebuilds the map when the size or the transparency preference changes.
- Optional prop: `bezel` in CSS pixels. Leave it unset to use the size-based default.
