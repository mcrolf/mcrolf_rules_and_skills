import * as React from "react"
import { useEffect, useId, useRef, useState, type CSSProperties } from "react"

import {
  createLensMap,
  readOptics,
  supportsBackdropRefraction,
  type LensMap,
  type Optics,
} from "@/lib/liquid-glass" // adjust to where you place liquid-glass.ts

/** Per-channel bend: red least, blue most. Each matrix keeps one channel. */
const DISPERSION = [
  { channel: "red", spread: 1, matrix: "1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" },
  { channel: "green", spread: 1.1, matrix: "0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" },
  { channel: "blue", spread: 1.2, matrix: "0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" },
]

type GlassLensProps = {
  /** Width of the curved rim in CSS pixels. Defaults to a share of the control's size. */
  bezel?: number
}

/**
 * The refracting layer of a Liquid Glass control. Place it as a direct child
 * of a `glass-chrome` element that is `relative isolate`. Where the browser can
 * refract the backdrop, the lens takes over the blur from its parent and bends
 * the backdrop at the rim; elsewhere it renders nothing visible.
 */
export function GlassLens({ bezel }: GlassLensProps) {
  const filterId = `glass-lens-${useId().replace(/[^a-zA-Z0-9-]/g, "")}`
  const lensRef = useRef<HTMLSpanElement>(null)
  const [lens, setLens] = useState<{ map: LensMap; optics: Optics } | null>(null)

  useEffect(() => {
    const element = lensRef.current
    if (!element) return

    const reducedTransparency = window.matchMedia("(prefers-reduced-transparency: reduce)")
    let frameId = 0
    const updateLens = () => {
      cancelAnimationFrame(frameId)
      frameId = requestAnimationFrame(() => {
        if (!supportsBackdropRefraction()) {
          setLens(null)
          return
        }
        // offset sizes ignore the press transform and include the lens's own 1px border.
        const radius = parseFloat(getComputedStyle(element).borderTopLeftRadius) || 0
        const map = createLensMap({
          width: element.offsetWidth,
          height: element.offsetHeight,
          radius,
          bezel,
        })
        setLens(map ? { map, optics: readOptics(element) } : null)
      })
    }

    const observer = new ResizeObserver(updateLens)
    observer.observe(element)
    reducedTransparency.addEventListener("change", updateLens)
    return () => {
      cancelAnimationFrame(frameId)
      observer.disconnect()
      reducedTransparency.removeEventListener("change", updateLens)
    }
  }, [bezel])

  const style = lens
    ? ({ "--glass-lens-filter": `url(#${filterId})` } as CSSProperties)
    : undefined

  return (
    <span
      ref={lensRef}
      aria-hidden="true"
      data-slot="glass-lens"
      data-refracting={lens ? "" : undefined}
      className="glass-lens"
      style={style}
    >
      {lens && (
        <svg width="0" height="0" className="absolute" focusable="false">
          <filter
            id={filterId}
            x="0"
            y="0"
            width={lens.map.width}
            height={lens.map.height}
            filterUnits="userSpaceOnUse"
            colorInterpolationFilters="sRGB"
          >
            {/* The --glass-backdrop recipe: blur, then contrast and brightness, then saturation. */}
            <feGaussianBlur in="SourceGraphic" stdDeviation={lens.optics.blur} />
            <feComponentTransfer>
              {(["feFuncR", "feFuncG", "feFuncB"] as const).map((Channel) => (
                <Channel
                  key={Channel}
                  type="linear"
                  slope={lens.optics.contrast * lens.optics.brightness}
                  intercept={(0.5 - 0.5 * lens.optics.contrast) * lens.optics.brightness}
                />
              ))}
            </feComponentTransfer>
            <feColorMatrix type="saturate" values={String(lens.optics.saturate)} result="backdrop" />
            <feImage
              href={lens.map.url}
              x="0"
              y="0"
              width={lens.map.width}
              height={lens.map.height}
              preserveAspectRatio="none"
              result="lens-map"
            />
            {/* Each color channel bends a little more than the last, like real glass dispersing light at its rim. */}
            {DISPERSION.map(({ channel, spread, matrix }) => (
              <React.Fragment key={channel}>
                <feDisplacementMap
                  in="backdrop"
                  in2="lens-map"
                  scale={lens.map.scale * spread}
                  xChannelSelector="R"
                  yChannelSelector="G"
                  result={`bent-${channel}`}
                />
                <feColorMatrix in={`bent-${channel}`} type="matrix" values={matrix} result={channel} />
              </React.Fragment>
            ))}
            <feBlend in="red" in2="green" mode="screen" result="red-green" />
            <feBlend in="red-green" in2="blue" mode="screen" />
          </filter>
        </svg>
      )}
    </span>
  )
}
