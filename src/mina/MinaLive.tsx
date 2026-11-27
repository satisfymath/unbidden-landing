import { useEffect, useRef, useState } from 'react'

/**
 * The mine in three dimensions, made of its own readings, with one real hour of the fleet moving over it (laboratory
 * mine; positions turned and moved). Loaded trucks in amber, empty ones in white, each with a short trail.
 * Data: /media/mina/mina-3d.json (cloud: x,y,z…; tracks: per truck t,x,y,z,loaded…). Reduced motion: one still frame.
 * Draws only while visible.
 */
type Geo = { cloud: number[]; tracks: number[][]; hour: number }

const INK = '243,241,236'
const AMBER = '245,183,0'
const HOUR_IN_SECONDS = 75 // one hour of the fleet, played in 75 s

export function MinaLive({ fallback }: { fallback: string }) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    const el = canvas.current
    if (!el) return
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    let geo: Geo | null = null
    let raf = 0
    let visible = true
    let alive = true
    const ctx = el.getContext('2d')
    if (!ctx) return

    // bounds of the cloud, to centre and scale the camera
    let cx = 0, cy = 0, cz = 0, r = 1
    const fit = (g: Geo) => {
      let minx = Infinity, maxx = -Infinity, miny = Infinity, maxy = -Infinity, minz = Infinity, maxz = -Infinity
      for (let i = 0; i < g.cloud.length; i += 3) {
        const x = g.cloud[i], y = g.cloud[i + 1], z = g.cloud[i + 2]
        if (x < minx) minx = x; if (x > maxx) maxx = x
        if (y < miny) miny = y; if (y > maxy) maxy = y
        if (z < minz) minz = z; if (z > maxz) maxz = z
      }
      cx = (minx + maxx) / 2; cy = (miny + maxy) / 2; cz = (minz + maxz) / 2
      r = Math.max(maxx - minx, maxy - miny) / 2
    }

    const size = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 2)
      const { width, height } = el.getBoundingClientRect()
      el.width = Math.max(1, Math.round(width * dpr))
      el.height = Math.max(1, Math.round(height * dpr))
    }

    const draw = (t: number) => {
      if (!geo) return
      const W = el.width, H = el.height
      const yaw = 0.6 + t * 0.018, pitch = 0.92
      const cs = Math.cos(yaw), sn = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch)
      const F = Math.min(W, H) * 1.3, dist = r * 2.5, zs = 1.7, ox = W * 0.52, oy = H * 0.56
      const proj = (x: number, y: number, z: number): [number, number] => {
        const X = x - cx, Y = y - cy, Z = (z - cz) * zs
        const xr = X * cs - Y * sn, yr = X * sn + Y * cs
        const f = F / (dist + yr * cp + Z * sp)
        return [ox + xr * f, oy - (Z * cp - yr * sp) * f]
      }
      ctx.clearRect(0, 0, W, H)
      ctx.globalCompositeOperation = 'lighter'
      const dot = Math.max(1, W / 900)
      for (let band = 0; band < 3; band++) {
        ctx.fillStyle = `rgba(${INK},${(0.16 * (0.55 + band * 0.3)).toFixed(3)})`
        for (let i = band * 3; i < geo.cloud.length; i += 9) {
          const [px, py] = proj(geo.cloud[i], geo.cloud[i + 1], geo.cloud[i + 2])
          ctx.fillRect(px, py, dot, dot)
        }
      }
      ctx.globalCompositeOperation = 'source-over'
      const now = 90 + ((t * geo.hour) / HOUR_IN_SECONDS) % (geo.hour - 180)
      ctx.lineCap = 'round'
      for (const tr of geo.tracks) {
        const n = tr.length / 5
        let lo = 0, hi = n - 1
        if (now <= tr[0] || now >= tr[hi * 5]) continue
        while (hi - lo > 1) { const m = (lo + hi) >> 1; if (tr[m * 5] <= now) lo = m; else hi = m }
        const a = lo * 5, b = hi * 5
        if (tr[b] - tr[a] > 120) continue // it was not reporting just then
        const k = (now - tr[a]) / (tr[b] - tr[a])
        const hx = tr[a + 1] + (tr[b + 1] - tr[a + 1]) * k, hy = tr[a + 2] + (tr[b + 2] - tr[a + 2]) * k, hz = tr[a + 3] + (tr[b + 3] - tr[a + 3]) * k
        const colour = tr[a + 4] ? AMBER : INK
        let [lx, ly] = proj(hx, hy, hz)
        ctx.lineWidth = 2 * dot
        for (let s = 0; s < 30 && lo - s >= 0; s++) {
          const q = (lo - s) * 5
          if (s && tr[q + 5] - tr[q] > 120) break
          const [px, py] = proj(tr[q + 1], tr[q + 2], tr[q + 3])
          ctx.strokeStyle = `rgba(${colour},${(0.5 * (1 - s / 30)).toFixed(3)})`
          ctx.beginPath(); ctx.moveTo(lx, ly); ctx.lineTo(px, py); ctx.stroke()
          lx = px; ly = py
        }
        const [px, py] = proj(hx, hy, hz)
        ctx.shadowColor = `rgba(${colour},.9)`; ctx.shadowBlur = 14 * dot
        ctx.fillStyle = `rgb(${colour})`; ctx.beginPath(); ctx.arc(px, py, 3.6 * dot, 0, 6.3); ctx.fill()
        ctx.shadowBlur = 0
      }
    }

    const start = performance.now()
    const loop = () => {
      if (!alive) return
      if (visible && !document.hidden) draw((performance.now() - start) / 1000)
      raf = requestAnimationFrame(loop)
    }

    const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting })
    io.observe(el)
    const onResize = () => { size(); if (reduce) draw(20) }
    window.addEventListener('resize', onResize)

    fetch('/media/mina/mina-3d.json')
      .then((res) => (res.ok ? res.json() : Promise.reject(new Error(String(res.status)))))
      .then((g: Geo) => {
        if (!alive) return
        geo = g
        fit(g)
        size()
        setReady(true)
        if (reduce) draw(20)
        else raf = requestAnimationFrame(loop)
      })
      .catch(() => { /* the still image stays */ })

    return () => {
      alive = false
      cancelAnimationFrame(raf)
      io.disconnect()
      window.removeEventListener('resize', onResize)
    }
  }, [])

  return (
    <>
      {!ready && <img src={fallback} alt="" width={1300} height={900} />}
      <canvas ref={canvas} className="mlive" data-ready={ready || undefined} aria-hidden="true" />
    </>
  )
}
