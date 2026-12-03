/**
 * Lens refraction for Liquid Glass controls.
 *
 * A displacement map tells an SVG `feDisplacementMap` where each pixel of the
 * backdrop should be sampled from. Near the rim the glass is curved, so the
 * backdrop is pulled in from further inside the shape, the way a thick convex
 * lens bends light at its edge. The flat middle samples straight through.
 *
 * Only Chromium applies SVG filters in `backdrop-filter`. Other browsers keep
 * the plain blurred material from `glass-chrome`.
 */

export type LensShape = {
  /** Size of the glass in CSS pixels. */
  width: number
  height: number
  /** Corner radius in CSS pixels; clamped to a capsule. */
  radius: number
  /** Width of the curved rim in CSS pixels. Defaults to about a sixth of the short side, 5 to 16px. */
  bezel?: number
}

export type LensMap = {
  url: string
  width: number
  height: number
  /** Largest backdrop offset in CSS pixels, at the very edge of the glass. */
  scale: number
}

const NEUTRAL = 128
const MAX_CHANNEL_OFFSET = 127

/**
 * How the glass treats the backdrop before bending it: the same values as the
 * CSS `--glass-backdrop` recipe, read from the element so variants apply.
 */
export type Optics = {
  blur: number
  contrast: number
  brightness: number
  saturate: number
}

export function readOptics(element: Element): Optics {
  const style = getComputedStyle(element)
  const read = (name: string, fallback: number) => {
    const value = parseFloat(style.getPropertyValue(name))
    return Number.isFinite(value) ? value : fallback
  }
  return {
    blur: read('--glass-blur', 22),
    contrast: read('--glass-contrast', 0.9),
    brightness: read('--glass-brightness', 1.08),
    saturate: read('--glass-saturate', 1.3),
  }
}

type UserAgentData = { brands?: { brand: string }[] }

export function supportsBackdropRefraction(): boolean {
  if (typeof window === 'undefined') return false
  if (window.matchMedia('(prefers-reduced-transparency: reduce)').matches) return false
  const userAgentData = (navigator as Navigator & { userAgentData?: UserAgentData }).userAgentData
  return userAgentData?.brands?.some(({ brand }) => brand === 'Chromium') ?? false
}

/**
 * Signed distance from a point to a rounded rectangle centred on the origin:
 * negative inside, positive outside. Also returns the outward surface normal.
 */
function roundedRectDistance(x: number, y: number, halfWidth: number, halfHeight: number, radius: number) {
  const qx = Math.abs(x) - (halfWidth - radius)
  const qy = Math.abs(y) - (halfHeight - radius)
  const outsideX = Math.max(qx, 0)
  const outsideY = Math.max(qy, 0)
  const cornerLength = Math.hypot(outsideX, outsideY)
  const distance = cornerLength + Math.min(Math.max(qx, qy), 0) - radius

  let normalX: number
  let normalY: number
  if (cornerLength > 0) {
    normalX = outsideX / cornerLength
    normalY = outsideY / cornerLength
  } else if (qx > qy) {
    normalX = 1
    normalY = 0
  } else {
    normalX = 0
    normalY = 1
  }
  return { distance, normalX: normalX * Math.sign(x || 1), normalY: normalY * Math.sign(y || 1) }
}

/**
 * How strongly the rim bends light at depth `t` (0 at the edge, 1 where the
 * glass turns flat). Steep at the edge and easing to nothing, like the slope of
 * a squircle-profiled bevel.
 */
function bendAt(t: number): number {
  return (1 - t) ** 2.4
}

/** Thick enough to read as a lens on small controls, capped so wide bars keep a flat middle. */
function defaultBezel(width: number, height: number): number {
  return Math.min(16, Math.max(5, Math.min(width, height) * 0.16))
}

export function createLensMap({ width, height, radius, bezel }: LensShape): LensMap | null {
  const pixelWidth = Math.round(width)
  const pixelHeight = Math.round(height)
  if (pixelWidth < 2 || pixelHeight < 2) return null

  const canvas = document.createElement('canvas')
  canvas.width = pixelWidth
  canvas.height = pixelHeight
  const context = canvas.getContext('2d')
  if (!context) return null

  const halfWidth = pixelWidth / 2
  const halfHeight = pixelHeight / 2
  const cornerRadius = Math.min(radius, halfWidth, halfHeight)
  const rim = Math.max(1, Math.min(bezel ?? defaultBezel(pixelWidth, pixelHeight), halfWidth, halfHeight))
  const image = context.createImageData(pixelWidth, pixelHeight)
  const { data } = image

  for (let row = 0; row < pixelHeight; row++) {
    for (let column = 0; column < pixelWidth; column++) {
      const x = column + 0.5 - halfWidth
      const y = row + 0.5 - halfHeight
      const { distance, normalX, normalY } = roundedRectDistance(x, y, halfWidth, halfHeight, cornerRadius)
      const depth = -distance
      const bend = depth >= 0 && depth < rim ? bendAt(depth / rim) : 0

      // Sample from inside the glass: displacement points against the outward normal.
      const index = (row * pixelWidth + column) * 4
      data[index] = NEUTRAL - normalX * bend * MAX_CHANNEL_OFFSET
      data[index + 1] = NEUTRAL - normalY * bend * MAX_CHANNEL_OFFSET
      data[index + 2] = NEUTRAL
      data[index + 3] = 255
    }
  }

  context.putImageData(image, 0, 0)
  return {
    url: canvas.toDataURL(),
    width: pixelWidth,
    height: pixelHeight,
    // feDisplacementMap moves by scale * (channel - 0.5), so the edge shifts by about scale / 2.
    scale: rim * 3,
  }
}
