/**
 * The charts of unbidden.cl/mina. Plain SVG and CSS: each one draws itself once, when it enters the screen (the
 * `.reveal` → `.is-in` of useReveal), and stays still with reduced motion. Every number comes from caso.json, which
 * scripts/mina/caso.py builds from the records of one run on a laboratory mine.
 */
import type { CSSProperties } from 'react'
import { CountUp } from '../console/CountUp'
import { CASO as caso, nf, usd } from './caso'
const dayLabel = (d: string) => d.replace(/^0/, '').replace('-', '/')

type Series = { label: string; unit: string; data: number[]; dec?: number; tone?: 'accent' | 'ink' }

/** Two series of the same days, one above the other, each on its own scale, with the day the change began marked. */
export function TwinLines({ days, top, bottom, mark, markLabel, label }: { days: string[]; top: Series; bottom: Series; mark: string; markLabel: string; label: string }) {
  const W = 640, H = 320, L = 8, R = 92, bandH = 104, gap = 52, T = 30
  const x = (i: number) => L + (i * (W - L - R)) / (days.length - 1)
  const mi = days.indexOf(mark)
  const band = (s: Series, y0: number) => {
    const lo = Math.min(...s.data), hi = Math.max(...s.data), pad = (hi - lo) * 0.12 || 1
    const y = (v: number) => y0 + bandH - ((v - lo + pad) / (hi - lo + 2 * pad)) * bandH
    const d = s.data.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join('')
    const last = s.data.length - 1
    return (
      <g className={`tl tl--${s.tone ?? 'ink'}`}>
        <text x={L} y={y0 - 14} className="ch-label">{s.label}</text>
        <path d={`${d}L${x(last)},${y0 + bandH}L${x(0)},${y0 + bandH}Z`} className="tl__area" />
        <path d={d} pathLength={1} className="tl__line" />
        <circle cx={x(0)} cy={y(s.data[0])} r={3.5} className="tl__dot" />
        <circle cx={x(last)} cy={y(s.data[last])} r={4.5} className="tl__dot tl__dot--end" />
        <text x={x(last) + 10} y={y(s.data[last]) + 4} className="ch-val">{nf(s.data[last], s.dec ?? 0)}<tspan className="ch-unit"> {s.unit}</tspan></text>
        <text x={x(0) + 8} y={y(s.data[0]) + (s.data[0] < s.data[last] ? -10 : 18)} className="ch-val ch-val--dim">{nf(s.data[0], s.dec ?? 0)}</text>
      </g>
    )
  }
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="chart" role="img" aria-label={label}>
      {mi >= 0 && (
        <g className="ch-mark">
          <line x1={x(mi)} x2={x(mi)} y1={T - 6} y2={T + 2 * bandH + gap} />
          <text x={x(mi) + 6} y={T - 12} className="ch-label ch-label--accent">{markLabel}</text>
        </g>
      )}
      {band(top, T + 14)}
      {band(bottom, T + 14 + bandH + gap)}
      <text x={L} y={H - 2} className="ch-label">{dayLabel(days[0])}</text>
      <text x={W - R} y={H - 2} className="ch-label" textAnchor="end">{dayLabel(days[days.length - 1])}</text>
    </svg>
  )
}

/** The value book: what each finding costs a month, longest first, and the sum. */
export function ValueBars() {
  const rows = caso.libro, max = rows[0].usd_mes
  return (
    <div className="vbars">
      <ol>
        {rows.map((r, i) => (
          <li key={r.label} style={{ '--w': Math.max(0.006, r.usd_mes / max), '--i': i } as CSSProperties}>
            <span className="vbars__label">{r.label}</span>
            <span className="vbars__track"><span className="vbars__bar" /></span>
            <span className="vbars__val mono">{usd(r.usd_mes)}</span>
          </li>
        ))}
      </ol>
      <p className="vbars__total">
        <span>Encontrado, al mes</span>
        <CountUp className="mono" value={caso.resumen.usd_mes_encontrado / 1e6} decimals={1} duration={1600} format={(n) => `US$ ${nf(n, 1)} M`} />
      </p>
    </div>
  )
}

/** The plant trial: lab samples, hour by hour, with the shifts where the collector was back at its dose shaded. */
export function TrialChart() {
  const { horas, con_dosis, muestras } = caso.prueba
  const W = 640, H = 260, L = 34, R = 12, T = 18, B = 34
  const h0 = horas[0], h1 = horas[horas.length - 1] + 1
  const x = (h: number) => L + ((h - h0) / (h1 - h0)) * (W - L - R)
  const ys = muestras.map((m) => m[1]), lo = Math.floor(Math.min(...ys) - 0.4), hi = Math.ceil(Math.max(...ys) + 0.4)
  const y = (v: number) => T + (1 - (v - lo) / (hi - lo)) * (H - T - B)
  const spans: [number, number][] = []
  con_dosis.forEach((on, i) => {
    if (!on) return
    const last = spans[spans.length - 1]
    if (last && last[1] === horas[i]) last[1] = horas[i] + 1
    else spans.push([horas[i], horas[i] + 1])
  })
  const isOn = (h: number) => spans.some(([a, b]) => h >= a && h < b)
  const ticks: number[] = []
  for (let v = lo; v <= hi; v += 1) ticks.push(v)
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="chart" role="img"
      aria-label={`Prueba de tres días: recuperación del laboratorio en ${muestras.length} muestras; sube en los turnos con el colector a su dosis.`}>
      {ticks.map((v) => (
        <g key={v} className="ch-grid"><line x1={L} x2={W - R} y1={y(v)} y2={y(v)} /><text x={L - 6} y={y(v) + 4} textAnchor="end" className="ch-label">{v}</text></g>
      ))}
      {spans.map(([a, b]) => <rect key={a} x={x(a)} y={T} width={x(b) - x(a)} height={H - T - B} className="tr__on" />)}
      <line x1={x(0)} x2={x(0)} y1={T - 8} y2={H - B} className="tr__start" />
      <text x={x(0) + 6} y={T + 2} className="ch-label ch-label--accent">empieza la prueba</text>
      {muestras.map(([h, r], i) => (
        <circle key={h} cx={x(h)} cy={y(r)} r={isOn(h) ? 5 : 4} className={`tr__pt${isOn(h) ? ' tr__pt--on' : ''}`} style={{ '--i': i } as CSSProperties} />
      ))}
      <text x={L} y={H - 8} className="ch-label">3 días antes</text>
      <text x={W - R} y={H - 8} textAnchor="end" className="ch-label">3 días de prueba</text>
    </svg>
  )
}

/** What the trials measured afterwards: the effect, its range, and what had been promised. */
export function Proven() {
  return (
    <ul className="proven">
      {caso.probadas.map((p, i) => {
        const max = Math.max(p.ic[1], p.esperado ?? 0) * 1.18
        const pct = (v: number) => `${(v / max) * 100}%`
        const dec = p.valor < 10 ? 1 : 0
        return (
          <li key={p.label} className="proven__item reveal" data-delay={String(i)}>
            <h3>{p.label}</h3>
            <p className="proven__num"><CountUp value={p.valor} decimals={dec} format={(n) => `${p.label.startsWith('Floculante') ? '−' : '+'}${nf(n, dec)}`} /> <span>{p.unidad}</span></p>
            <div className="proven__scale" aria-hidden="true">
              <span className="proven__bar" style={{ width: pct(p.valor) }} />
              <span className="proven__ci" style={{ left: pct(p.ic[0]), width: `calc(${pct(p.ic[1])} - ${pct(p.ic[0])})` }} />
              {p.esperado != null && <span className="proven__exp" style={{ left: pct(p.esperado) }} />}
            </div>
            <p className="proven__note">
              rango {nf(p.ic[0], dec)} a {nf(p.ic[1], dec)}{p.esperado != null ? ` · prometido ${nf(p.esperado, dec)}` : ''}
            </p>
            <p className="proven__usd mono">{usd(p.usd_mes)} al mes</p>
          </li>
        )
      })}
    </ul>
  )
}

/** The dump experiment: minutes per trip to each dump, and the saving measured again after the decision. */
export function DumpChart() {
  const b = caso.botadero, max = b.min_lejos * 1.08
  const row = (label: string, min: number, n: number, tone: string) => (
    <li style={{ '--w': min / max } as CSSProperties} className={tone}>
      <span className="dump__label">{label}<small>{nf(n)} viajes</small></span>
      <span className="vbars__track"><span className="vbars__bar" /></span>
      <span className="vbars__val mono">{nf(min, 1)} min</span>
    </li>
  )
  return (
    <div className="dump">
      <ol className="vbars">
        {row(`Estéril a ${b.lejos}`, b.min_lejos, b.n_lejos, 'is-dim')}
        {row(`Estéril a ${b.cerca}`, b.min_cerca, b.n_cerca, '')}
      </ol>
      <dl className="dump__facts">
        <div><dt>ahorro por viaje</dt><dd className="mono">{nf(b.ahorro, 1)} min</dd></div>
        <div><dt>horas de camión al día</dt><dd className="mono">{nf(b.horas_dia, 1)} h</dd></div>
        <div><dt>medido de nuevo, {nf(b.despues.viajes)} viajes después</dt><dd className="mono">{nf(b.despues.ahorro, 1)} min</dd></div>
      </dl>
    </div>
  )
}

/** Trucks the dispatch did not see: their hauling, counted from the engine. */
export function TrucksUncounted() {
  const f = caso.flota, entries = Object.entries(f.por_camion), max = Math.max(...entries.map(([, v]) => v))
  return (
    <div className="uncounted">
      <ol className="vbars">
        {entries.map(([k, v], i) => (
          <li key={k} style={{ '--w': v / max, '--i': i } as CSSProperties}>
            <span className="vbars__label mono">{k}</span>
            <span className="vbars__track"><span className="vbars__bar" /></span>
            <span className="vbars__val mono">{nf(v)} ciclos</span>
          </li>
        ))}
      </ol>
      <p className="uncounted__sum"><CountUp value={f.toneladas} duration={1600} format={(n) => nf(n)} /> <span>toneladas que el despacho no contó, en 14 días</span></p>
    </div>
  )
}

/** The systems a mine already has, read by Unbidden, and what comes out: findings, value, trials, results. */
export function Flow({ systems }: { systems: string[] }) {
  const W = 720, H = 380, cx = 400, cy = H / 2
  const outs = ['Hallazgos', 'Valor en US$', 'Pruebas', 'Resultados medidos']
  const sy = (i: number) => 26 + (i * (H - 52)) / (systems.length - 1)
  const oy = (i: number) => 70 + (i * (H - 140)) / (outs.length - 1)
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="chart flow" role="img"
      aria-label={`Unbidden lee ${systems.length} sistemas de la faena, solo para leer, y entrega hallazgos, su valor, pruebas y resultados medidos.`}>
      {systems.map((s, i) => (
        <g key={s}>
          <path d={`M150,${sy(i)} C260,${sy(i)} 280,${cy} ${cx - 46},${cy}`} className="flow__in" style={{ '--i': i } as CSSProperties} />
          <text x={140} y={sy(i) + 4} textAnchor="end" className="ch-label flow__sys">{s}</text>
          <circle cx={150} cy={sy(i)} r={3} className="flow__node" />
        </g>
      ))}
      {outs.map((o, i) => (
        <g key={o}>
          <path d={`M${cx + 46},${cy} C${cx + 120},${cy} ${cx + 110},${oy(i)} ${W - 170},${oy(i)}`} className="flow__out" style={{ '--i': i } as CSSProperties} />
          <circle cx={W - 170} cy={oy(i)} r={4} className="flow__node flow__node--out" />
          <text x={W - 158} y={oy(i) + 5} className="ch-val flow__res">{o}</text>
        </g>
      ))}
      <circle cx={cx} cy={cy} r={44} className="flow__halo" />
      {/* the official mark (src/ui/Logo.tsx), its ring centred on the halo (the arc's centre is 42.2, 47.8); Unbidden's dot is white */}
      <g className="flow__core" transform={`translate(${cx - 42.2 * 0.8},${cy - 47.8 * 0.8}) scale(0.8)`}>
        <path d="M 71.8 27.3 A 36 36 0 1 1 66.9 21.6" fill="none" stroke="currentColor" strokeWidth={3} strokeLinecap="round" />
        <circle cx={75} cy={16.7} r={4.8} fill="currentColor" />
      </g>
      <text x={cx} y={cy + 70} textAnchor="middle" className="ch-label">solo lectura</text>
    </svg>
  )
}

/** A small meter under each exam score: how much of the whole it got. */
export function Meter({ value }: { value: string }) {
  const m = /^(\d+)\/(\d+)$/.exec(value)
  if (!m) return null
  const f = Number(m[1]) / Number(m[2])
  return <span className="meter" aria-hidden="true"><span style={{ '--w': f } as CSSProperties} className={f === 1 ? 'is-full' : f === 0 ? 'is-zero' : ''} /></span>
}
