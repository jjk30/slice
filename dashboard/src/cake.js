// The budget cake: an oblique drawing of a layer cake with the spent share cut out.
// Pure geometry, no DOM. BudgetCake.vue draws what this returns.
//
// Angles are in degrees, clockwise from three o'clock on the page. The cut starts at
// CUT_START and opens clockwise, so the first bite faces the reader.

const CX = 300
const CY = 196
const RX = 212
const RY = 92
const HEIGHT = 118
const CUT_START = 22

const INK = '#33071b'
const ICING = '#fff'
const SIDE = '#ff86d3'
const SIDE_LOW = '#ee56bd'
const SPONGE = '#fed6a6'
const SHINE = '#f8d5f1'

// The layers seen on a cut face, as [from, to, colour] measured down from the icing.
const LAYERS = [
  [0, 26, ICING],
  [26, 50, SPONGE],
  [50, 62, SIDE],
  [62, 86, SPONGE],
  [86, 98, SIDE],
  [98, HEIGHT, SPONGE],
]

// The icing drips down the front, as [angle, length].
const DRIPS = [[8, 26], [31, 44], [50, 18], [72, 38], [96, 22], [118, 50], [141, 24], [163, 34]]

// A point on the rim at `angle`, `scale` times the radius out, `down` pixels lower.
function rim(angle, scale = 1, down = 0) {
  const r = (angle * Math.PI) / 180
  return [CX + RX * scale * Math.cos(r), CY + RY * scale * Math.sin(r) + down]
}

function line(points) {
  return points.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join('L')
}

function arc(from, to, scale, down) {
  const steps = Math.max(2, Math.ceil(Math.abs(to - from) / 2))
  return Array.from({ length: steps + 1 }, (_, i) => rim(from + ((to - from) * i) / steps, scale, down))
}

function dripLength(angle) {
  return DRIPS.reduce(
    (longest, [at, extra]) => Math.max(longest, 20 + extra * Math.exp(-(((angle - at) / 6.5) ** 4))),
    20,
  )
}

const fill = (points, colour) => ({ d: `M${line(points)}Z`, fill: colour })
const stroke = (points, colour = INK) => ({ d: `M${line(points)}`, fill: 'none', stroke: colour })

// One flat face of the cut, from the middle out to the rim at `angle`.
function face(angle) {
  const [x, y] = rim(angle)
  const shapes = LAYERS.map(([top, bottom, colour]) =>
    fill([[CX, CY + top], [x, y + top], [x, y + bottom], [CX, CY + bottom]], colour),
  )
  shapes.push({
    d: `M${line([[CX, CY], [x, y], [x, y + HEIGHT], [CX, CY + HEIGHT]])}Z`,
    fill: 'none',
    stroke: INK,
  })
  return shapes
}

// The stretches of the outer wall that face the reader (0 to 180) and are still there.
// Past 360 the cut has come round to the front again and is eating the last piece.
function frontSpans(start, end) {
  if (end > 360) return [[end - 360, start]]
  return end < 180 ? [[0, start], [end, 180]] : [[0, start]]
}

// The cake as path shapes, back to front. `eaten` is the spent share, 0 to 1.
export function cakeShapes(eaten) {
  const share = Math.min(1, Math.max(0, Number.isFinite(eaten) ? eaten : 0))
  if (share >= 0.999) return []
  const cut = share > 0.004
  const start = CUT_START
  const end = CUT_START + share * 360
  const spans = cut ? frontSpans(start, end) : [[0, 180]]
  const shapes = cut ? face(start) : []

  for (const [from, to] of spans) {
    shapes.push({ ...fill([...arc(from, to, 1, 0), ...arc(to, from, 1, HEIGHT)], SIDE), stroke: INK })
    shapes.push(fill([...arc(from, to, 0.992, HEIGHT - 16), ...arc(to, from, 0.992, HEIGHT - 3)], SIDE_LOW))
    const steps = Math.max(2, Math.ceil((to - from) / 1.5))
    const drips = Array.from({ length: steps + 1 }, (_, i) => {
      const angle = to - ((to - from) * i) / steps
      return rim(angle, 1.012, dripLength(angle))
    })
    shapes.push(fill([...arc(from, to, 1.012, -2), ...drips], ICING))
    shapes.push(stroke([rim(to, 1.012), ...drips, rim(from, 1.012)]))
  }

  if (cut && end > 90 && end < 270) shapes.push(...face(end))

  // The top is outlined only along the back and the cut, so top and sides read as one.
  shapes.push(
    fill(cut ? [[CX, CY], ...arc(end, start + 360, 1.012, 0)] : arc(0, 360, 1.012, 0), ICING),
  )
  const back = cut ? [Math.max(end, 180), Math.min(start + 360, 360)] : [180, 360]
  if (back[1] > back[0]) shapes.push(stroke(arc(back[0], back[1], 1.012, 0)))
  if (cut) shapes.push(stroke([rim(end, 1.012), [CX, CY], rim(start, 1.012)]))
  for (const [from, to] of spans) {
    if (to - from > 40) shapes.push(stroke(arc(from + 14, to - 14, 0.94, 1), SHINE))
  }
  return shapes
}

// Ten cherries, one for each tenth of the budget, furthest away first.
export const CHERRIES = Array.from({ length: 10 }, (_, i) => {
  const [x, y] = rim(CUT_START + 18 + i * 36, 0.72)
  return { index: i, x, y }
}).sort((a, b) => a.y - b.y)

// A cherry goes when the cut reaches it.
export function cherryEaten(index, eaten) {
  return Number.isFinite(eaten) && eaten >= (index + 0.28) / 10
}
