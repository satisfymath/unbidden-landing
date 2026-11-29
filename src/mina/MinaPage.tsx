import { useState } from 'react'
import { CountUp } from '../console/CountUp'
import { useReveal } from '../hooks/useReveal'
import { CASO, nf, RESUMEN, usd } from './caso'
import { DumpChart, Flow, Meter, Proven, TrialChart, TrucksUncounted, TwinLines, ValueBars } from './Charts'
import { MinaLive } from './MinaLive'
import { CONTACT_EMAIL, EXAMS, FINDS, HERO, LAB_NOTE, PILOT, STEPS, SYSTEMS, TRUST, VIDEOS } from './content'
import './mina.css'

const shown = VIDEOS.filter((v) => v.youtubeId || import.meta.env.DEV)
const mail = CONTACT_EMAIL ? `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent('Unbidden en nuestra faena')}` : '#contacto'

const SECTIONS = [
  { id: 'encuentra', label: 'Qué encuentra' },
  { id: 'caso', label: 'Un caso' },
  { id: 'flota', label: 'Flota' },
  { id: 'como', label: 'Cómo trabaja' },
  { id: 'examenes', label: 'Pruebas' },
  ...(shown.length > 0 ? [{ id: 'videos', label: 'Videos' }] : []),
  { id: 'contacto', label: 'Cómo se contrata' },
]
const n = (id: string) => String(SECTIONS.findIndex((s) => s.id === id) + 1).padStart(2, '0')

function Mark({ size = 22 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" aria-hidden="true">
      <path d="M 71.8 27.3 A 36 36 0 1 1 66.9 21.6" fill="none" stroke="currentColor" strokeWidth="3.6" strokeLinecap="round" />
      <circle cx="75" cy="16.7" r="5.2" fill="currentColor" />
    </svg>
  )
}

function Nav() {
  return (
    <nav className="mnav" aria-label="Principal">
      <a className="mnav__brand" href="#inicio" aria-label="Unbidden, volver al inicio">
        <Mark /> <span className="mnav__word">UNBiDDEN</span>
      </a>
      <ul className="mnav__links">
        {SECTIONS.filter((s) => s.id !== 'contacto').map((s) => <li key={s.id}><a href={`#${s.id}`}>{s.label}</a></li>)}
      </ul>
      <a className="btn btn--primary btn--sm" href="#contacto">Conversemos</a>
    </nav>
  )
}

function Head({ id, eyebrow, title, lede }: { id: string; eyebrow: string; title: string; lede?: string }) {
  return (
    <div className="section__head">
      <p className="eyebrow"><span className="eyebrow__n">{n(id)}</span>{eyebrow}</p>
      <h2 className="h2 reveal">{title}</h2>
      {lede && <p className="lede reveal" data-delay="1">{lede}</p>}
    </div>
  )
}

function Video({ v }: { v: (typeof VIDEOS)[number] }) {
  const [on, setOn] = useState(false)
  const poster = `/media/mina/${v.key}.jpg`
  return (
    <figure className="mvid reveal">
      <div className="mvid__frame">
        {on && v.youtubeId ? (
          <iframe src={`https://www.youtube-nocookie.com/embed/${v.youtubeId}?autoplay=1&rel=0`} title={v.title}
            allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowFullScreen />
        ) : (
          <button type="button" className="mvid__poster" onClick={() => setOn(true)} disabled={!v.youtubeId}
            aria-label={v.youtubeId ? `Ver «${v.title}»` : `${v.title}: falta el enlace de YouTube`}>
            <img src={poster} alt="" width={1280} height={720} loading="lazy" decoding="async" />
            {v.youtubeId ? <span className="mvid__play" aria-hidden="true">▶</span> : <span className="mvid__todo">falta el enlace de YouTube</span>}
          </button>
        )}
      </div>
      <figcaption><span>{v.title}</span><span className="mono">{v.minutes}{v.lang === 'en' ? ' · English' : ''}</span></figcaption>
    </figure>
  )
}

/** One step of the case: the story on one side, its chart on the other. */
function Beat({ k, title, children, chart, flip }: { k: string; title: string; children: React.ReactNode; chart: React.ReactNode; flip?: boolean }) {
  return (
    <article className={`beat${flip ? ' beat--flip' : ''}`}>
      <div className="beat__text reveal">
        <p className="beat__k mono">{k}</p>
        <h3>{title}</h3>
        {children}
      </div>
      <figure className="beat__chart tile reveal" data-delay="1">{chart}</figure>
    </article>
  )
}

export function MinaPage() {
  const ref = useReveal<HTMLDivElement>()
  const R = RESUMEN, M = CASO.molino, C = CASO.colector, last = CASO.dias.length - 1
  return (
    <div ref={ref}>
      <a className="skip-link" href="#encuentra">Ir al contenido</a>
      <Nav />
      <main>
        <header id="inicio" className="mhero">
          <div className="mhero__art" aria-hidden="true">
            <MinaLive fallback="/media/mina/mina-3d.jpg" />
            <p className="mhero__legend mono"><i className="dot dot--amber" />cargado <i className="dot" />vacío · una hora de la flota, faena de laboratorio</p>
          </div>
          <div className="container mhero__body">
            <p className="eyebrow reveal">{HERO.eyebrow}</p>
            <h1 className="mhero__title reveal" data-delay="1">{HERO.title[0]}<br /><span>{HERO.title[1]}</span></h1>
            <p className="lede reveal" data-delay="2">{HERO.lede}</p>
            <div className="mhero__cta reveal" data-delay="3">
              <a className="btn btn--primary" href="#contacto">Conversemos</a>
              <a className="btn btn--secondary" href="#caso">Ver un caso completo</a>
            </div>
            <ul className="msys reveal" data-delay="3" aria-label="Sistemas que lee">
              {SYSTEMS.map((s) => <li key={s}>{s}</li>)}
            </ul>
          </div>
        </header>

        <section className="mstats" aria-label="Una corrida, en cifras">
          <div className="container">
            <dl className="mstats__grid reveal">
              <div><dt>sistemas conectados, solo para leer</dt><dd><CountUp value={R.sistemas} decimals={0} /></dd></div>
              <div><dt>minutos hasta el primer informe</dt><dd><CountUp value={R.minutos_primer_informe} decimals={1} format={(v) => nf(v, 1)} /></dd></div>
              <div><dt>instrumentos identificados solo</dt><dd><CountUp value={R.instrumentos} decimals={0} format={(v) => nf(v)} /></dd></div>
              <div><dt>pérdidas encontradas, al mes</dt><dd className="is-accent"><CountUp value={R.usd_mes_encontrado / 1e6} format={(v) => `US$ ${nf(v, 1)} M`} /></dd></div>
              <div><dt>comprobado con pruebas, al mes</dt><dd><CountUp value={R.usd_mes_comprobado / 1e6} format={(v) => `US$ ${nf(v, 1)} M`} /></dd></div>
            </dl>
            <p className="mstats__note">Una corrida registrada sobre una faena de laboratorio: {R.camiones} camiones, una planta concentradora y {R.sistemas} sistemas.</p>
          </div>
        </section>

        <section id="encuentra" className="section">
          <div className="container">
            <Head id="encuentra" eyebrow="Qué encuentra" title="Lo que ningún sistema ve solo."
              lede="Cada sistema ve su parte. Unbidden los cruza: el motor del camión con el despacho, el historiador con el laboratorio, la planta con mantención." />
            <ul className="mgrid">
              {FINDS.map((f, i) => (
                <li key={f.title} className="tile mcard reveal" data-delay={String(i % 4)}>
                  <span className="eyebrow">{f.area}</span><h3>{f.title}</h3><p>{f.text}</p>
                </li>
              ))}
            </ul>
          </div>
        </section>

        <section id="caso" className="section">
          <div className="container">
            <Head id="caso" eyebrow="Un caso, de principio a fin" title="De una señal que nadie vio a dinero medido."
              lede={`Catorce días de datos de una faena de laboratorio. Esto encontró Unbidden sin que nadie se lo pidiera, y esto pasó cuando la planta probó lo que propuso.`} />
            <div className="beats">
              <Beat k="1 · lo encuentra" title="El mineral se endureció y nadie lo avisó."
                chart={<TwinLines days={CASO.dias} mark={M.desde} markLabel={`desde el ${M.desde.replace('-', '/')}`}
                  label={`Desde el ${M.desde}: el molino pasa de ${M.tph[0]} a ${M.tph[last]} toneladas por hora y gasta de ${nf(M.kwh_t[0], 2)} a ${nf(M.kwh_t[last], 2)} kWh por tonelada.`}
                  top={{ label: 'Mineral al molino', unit: 't/h', data: M.tph, tone: 'ink' }}
                  bottom={{ label: 'Energía por tonelada', unit: 'kWh/t', data: M.kwh_t, dec: 1, tone: 'accent' }} />}>
                <p>Cruzando la mina con la planta: desde el {M.desde.replace('-', '/')} el molino gasta más energía por tonelada y el mineral que entra baja de {nf(M.tph[0])} a {nf(M.tph[last])} toneladas por hora. Ningún sistema lo reportó como problema.</p>
              </Beat>
              <Beat flip k="2 · lo explica" title="La dosis bajó, y el cobre se fue con el relave."
                chart={<TwinLines days={CASO.dias} mark={C.desde} markLabel={`desde el ${C.desde.replace('-', '/')}`}
                  label={`Desde el ${C.desde}: la dosis de colector baja de ${nf(C.dosis[0], 1)} a ${nf(C.dosis[last - 1], 1)} gramos por tonelada y la recuperación del laboratorio cae.`}
                  top={{ label: 'Dosis de colector', unit: 'g/t', data: C.dosis, dec: 1, tone: 'accent' }}
                  bottom={{ label: 'Recuperación de cobre (laboratorio)', unit: '%', data: C.rec_lab, dec: 1, tone: 'ink' }} />}>
                <p>La dosis de colector bajó un 24 % y la recuperación del laboratorio cayó con ella. Unbidden une los dos sistemas, descarta que sea la ley del mineral y lo dice con sus cifras.</p>
              </Beat>
              <Beat k="3 · lo valora" title="Cada hallazgo, en dólares."
                chart={<ValueBars />}>
                <p>Cada hallazgo entra a un libro de valor con su monto, su supuesto y qué hacer. Las tarifas que no están en ningún sistema se las pregunta a una persona: no las inventa.</p>
              </Beat>
              <Beat flip k="4 · lo prueba" title="Una prueba con turnos con y sin el cambio."
                chart={<TrialChart />}>
                <p>No basta con avisar. Unbidden diseña la prueba, una persona la aprueba y la planta la corre tres días: el colector vuelve a su dosis en algunos turnos y no en otros. El laboratorio lo confirma muestra a muestra.</p>
              </Beat>
            </div>
            <div className="proven__wrap">
              <h3 className="proven__title reveal">Medido, no estimado.</h3>
              <p className="lede reveal" data-delay="1">Al terminar, Unbidden mide el resultado con los datos que llegaron después, lo compara con lo prometido y lo deja en seguimiento.</p>
              <Proven />
              <p className="proven__total reveal">
                <span>Comprobado en tres días de prueba</span>
                <strong className="mono">{usd(R.usd_mes_comprobado)} al mes</strong>
              </p>
            </div>
          </div>
        </section>

        <section id="flota" className="section">
          <div className="container">
            <Head id="flota" eyebrow="La flota" title="Lo que tu flota ya sabe."
              lede={`${R.camiones_con_problema} de ${R.camiones} camiones tenían un problema que ningún sistema reportaba. Unbidden los encuentra en el motor, la telemetría y el despacho, juntos.`} />
            <div className="fleet">
              <div className="fleet__card tile reveal">
                <h3>Producción que el despacho no contó</h3>
                <p>Camiones que trabajan sin reportar posición: el despacho no ve sus ciclos, el motor sí.</p>
                <TrucksUncounted />
              </div>
              <div className="fleet__card tile reveal" data-delay="1">
                <h3>¿A qué botadero conviene ir?</h3>
                <p>Lo compara en {nf(CASO.botadero.viajes)} viajes que la flota ya hizo, propone una prueba con camiones sorteados y vuelve a medir.</p>
                <DumpChart />
              </div>
            </div>
          </div>
        </section>

        <section id="como" className="section">
          <div className="container">
            <Head id="como" eyebrow="Cómo trabaja" title="De los datos a una decisión medida."
              lede="Encontrar no basta: cada hallazgo termina en una prueba que una persona aprueba, y en una medición de lo que pasó." />
            <figure className="flow__fig reveal"><Flow systems={['Despacho', 'Telemetría', 'Historiador', 'Laboratorio', 'Mantención', 'Combustible', 'Neumáticos', 'Informes']} /></figure>
            <ol className="msteps">
              {STEPS.map((s, i) => (
                <li key={s.n} className="reveal" data-delay={String(i % 4)}><span className="mono">{s.n}</span><h3>{s.title}</h3><p>{s.text}</p></li>
              ))}
            </ol>
            <ul className="mtrust">
              {TRUST.map((t) => <li key={t.title} className="reveal"><h3>{t.title}</h3><p>{t.text}</p></li>)}
            </ul>
          </div>
        </section>

        <section id="examenes" className="section">
          <div className="container">
            <Head id="examenes" eyebrow="Pruebas" title="Probado en faenas que nunca vio." lede={EXAMS.note} />
            <div className="mtable reveal" role="region" aria-label="Resultados de los siete exámenes" tabIndex={0}>
              <table>
                <thead><tr><th scope="col"><span className="sr-only">Resultado</span></th>{EXAMS.mines.map((m, i) => <th key={m} scope="col">{m}{EXAMS.blind[i] && <sup>*</sup>}</th>)}</tr></thead>
                <tbody>
                  {EXAMS.rows.map((r) => (
                    <tr key={r.label}><th scope="row">{r.label}</th>{r.values.map((v, i) => <td key={i} className="mono">{v}<Meter value={v} /></td>)}</tr>
                  ))}
                </tbody>
              </table>
              <p className="mtable__foot">* a ciegas: nunca se había corrido sobre esa faena.</p>
            </div>
          </div>
        </section>

        {shown.length > 0 && (
          <section id="videos" className="section">
            <div className="container">
              <Head id="videos" eyebrow="Videos" title="Míralo trabajar." lede="Corridas reales, de principio a fin, grabadas en la terminal y en el panel de Unbidden." />
              <div className="mvids">{shown.map((v) => <Video key={v.key} v={v} />)}</div>
            </div>
          </section>
        )}

        <section className="mband" aria-label="Unbidden">
          <picture>
            <source srcSet="/media/mina/unbidden-tierra.webp" type="image/webp" />
            <img src="/media/mina/unbidden-tierra.jpg" alt="Unbidden: intelligence that doesn’t wait for instructions" width={1600} height={900} loading="lazy" decoding="async" />
          </picture>
        </section>

        <section id="contacto" className="section mcontact">
          <div className="container">
            <Head id="contacto" eyebrow="Cómo se contrata" title="Un piloto en tu faena."
              lede="Unbidden se contrata por faena. Empieza con un piloto sobre los sistemas que ya tienes." />
            <ol className="mpilot">
              {PILOT.map((p, i) => <li key={p.title} className="reveal" data-delay={String(i)}><span className="mono">{String(i + 1).padStart(2, '0')}</span><h3>{p.title}</h3><p>{p.text}</p></li>)}
            </ol>
            <div className="mcontact__cta reveal">
              {CONTACT_EMAIL
                ? <a className="btn btn--primary" href={mail}>Escríbenos: {CONTACT_EMAIL}</a>
                : <span className="mcontact__todo mono">correo de contacto por definir</span>}
            </div>
          </div>
        </section>
      </main>
      <footer className="mfoot">
        <div className="container mfoot__grid">
          <p>{LAB_NOTE}</p>
          <p><a href="/">Unbidden</a> · inteligencia que no espera instrucciones.</p>
        </div>
      </footer>
    </div>
  )
}
