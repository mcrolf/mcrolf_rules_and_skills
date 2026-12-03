/**
 * Liquid Aqua lens, without a framework. ES module.
 *
 *   import { attachGlassLens } from './glass-lens.js'
 *   const detach = attachGlassLens(document.querySelector('.my-button'))
 *
 * The host must have the `glass-chrome` class from liquid-aqua.css. The lens
 * is a span prepended to the host: it carries the material (tint, rim, gloss,
 * glow) everywhere, and in Chromium it also bends the backdrop at the rim with
 * an SVG displacement map sized to the host. Other browsers keep the blur.
 *
 * Keep this file in step with assets/react/liquid-glass.ts and glass-lens.tsx.
 */

const NEUTRAL = 128
const MAX_CHANNEL_OFFSET = 127

/** Per-channel bend: red least, blue most. Each matrix keeps one channel. */
const DISPERSION = [
  ['red', 1, '1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0'],
  ['green', 1.1, '0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0'],
  ['blue', 1.2, '0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0'],
]

let lensCount = 0

export function supportsBackdropRefraction() {
  if (typeof window === 'undefined') return false
  if (window.matchMedia('(prefers-reduced-transparency: reduce)').matches) return false
  return navigator.userAgentData?.brands?.some(({ brand }) => brand === 'Chromium') ?? false
}

/** The --glass-backdrop inputs, read from the element so variants apply. */
export function readOptics(element) {
  const style = getComputedStyle(element)
  const read = (name, fallback) => {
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

/** Signed distance to a rounded rectangle centred on the origin, plus the outward normal. */
function roundedRectDistance(x, y, halfWidth, halfHeight, radius) {
  const qx = Math.abs(x) - (halfWidth - radius)
  const qy = Math.abs(y) - (halfHeight - radius)
  const outsideX = Math.max(qx, 0)
  const outsideY = Math.max(qy, 0)
  const cornerLength = Math.hypot(outsideX, outsideY)
  const distance = cornerLength + Math.min(Math.max(qx, qy), 0) - radius
  let normalX = 0
  let normalY = 1
  if (cornerLength > 0) {
    normalX = outsideX / cornerLength
    normalY = outsideY / cornerLength
  } else if (qx > qy) {
    normalX = 1
    normalY = 0
  }
  return { distance, normalX: normalX * Math.sign(x || 1), normalY: normalY * Math.sign(y || 1) }
}

/** Bend at depth t (0 at the edge, 1 where the glass turns flat): steep at the rim, then nothing. */
const bendAt = (t) => (1 - t) ** 2.4

/** About a sixth of the short side, 5 to 16px: a lens on small controls, a flat middle on bars. */
const defaultBezel = (width, height) => Math.min(16, Math.max(5, Math.min(width, height) * 0.16))

/**
 * Displacement map for a rounded rectangle: red and green encode where each
 * backdrop pixel is sampled from. At the rim it samples from further inside.
 */
export function createLensMap({ width, height, radius, bezel }) {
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
      const index = (row * pixelWidth + column) * 4
      data[index] = NEUTRAL - normalX * bend * MAX_CHANNEL_OFFSET
      data[index + 1] = NEUTRAL - normalY * bend * MAX_CHANNEL_OFFSET
      data[index + 2] = NEUTRAL
      data[index + 3] = 255
    }
  }

  context.putImageData(image, 0, 0)
  return { url: canvas.toDataURL(), width: pixelWidth, height: pixelHeight, scale: rim * 3 }
}

/**
 * The filter does blur, contrast, brightness, and saturation itself, then the
 * per-channel bend. Chromium drops CSS filter functions that follow a url()
 * in backdrop-filter, and stops painting the layer when they precede it.
 * Do not set edgeMode on the blur: Chromium then loses the displacement.
 */
function filterMarkup(id, map, optics) {
  const slope = optics.contrast * optics.brightness
  const intercept = (0.5 - 0.5 * optics.contrast) * optics.brightness
  const channels = DISPERSION.map(
    ([channel, spread, matrix]) =>
      `<feDisplacementMap in="backdrop" in2="lens-map" scale="${map.scale * spread}" xChannelSelector="R" yChannelSelector="G" result="bent-${channel}"/>` +
      `<feColorMatrix in="bent-${channel}" type="matrix" values="${matrix}" result="${channel}"/>`,
  ).join('')
  return (
    `<svg width="0" height="0" style="position:absolute" focusable="false" aria-hidden="true">` +
    `<filter id="${id}" x="0" y="0" width="${map.width}" height="${map.height}" filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB">` +
    `<feGaussianBlur in="SourceGraphic" stdDeviation="${optics.blur}"/>` +
    `<feComponentTransfer>` +
    ['R', 'G', 'B'].map((c) => `<feFunc${c} type="linear" slope="${slope}" intercept="${intercept}"/>`).join('') +
    `</feComponentTransfer>` +
    `<feColorMatrix type="saturate" values="${optics.saturate}" result="backdrop"/>` +
    `<feImage href="${map.url}" x="0" y="0" width="${map.width}" height="${map.height}" preserveAspectRatio="none" result="lens-map"/>` +
    channels +
    `<feBlend in="red" in2="green" mode="screen" result="red-green"/>` +
    `<feBlend in="red-green" in2="blue" mode="screen"/>` +
    `</filter></svg>`
  )
}

/**
 * Adds the lens layer to a `glass-chrome` host and keeps its map sized to the
 * host. Returns a function that removes the lens and its observers.
 */
export function attachGlassLens(host, { bezel } = {}) {
  if (getComputedStyle(host).position === 'static') host.style.position = 'relative'
  host.style.isolation = 'isolate'

  const id = `glass-lens-${++lensCount}`
  const lens = document.createElement('span')
  lens.className = 'glass-lens'
  lens.dataset.slot = 'glass-lens'
  lens.setAttribute('aria-hidden', 'true')
  host.prepend(lens)

  const reducedTransparency = window.matchMedia('(prefers-reduced-transparency: reduce)')
  let frameId = 0

  const clear = () => {
    lens.replaceChildren()
    lens.removeAttribute('data-refracting')
    lens.style.removeProperty('--glass-lens-filter')
  }

  const update = () => {
    cancelAnimationFrame(frameId)
    frameId = requestAnimationFrame(() => {
      if (!supportsBackdropRefraction()) {
        clear()
        return
      }
      // offset sizes ignore transforms (the press swell) and include the lens's 1px overhang.
      const radius = parseFloat(getComputedStyle(lens).borderTopLeftRadius) || 0
      const map = createLensMap({ width: lens.offsetWidth, height: lens.offsetHeight, radius, bezel })
      if (!map) {
        clear()
        return
      }
      lens.innerHTML = filterMarkup(id, map, readOptics(lens))
      lens.style.setProperty('--glass-lens-filter', `url(#${id})`)
      lens.setAttribute('data-refracting', '')
    })
  }

  const observer = new ResizeObserver(update)
  observer.observe(lens)
  reducedTransparency.addEventListener('change', update)

  return () => {
    cancelAnimationFrame(frameId)
    observer.disconnect()
    reducedTransparency.removeEventListener('change', update)
    lens.remove()
  }
}
