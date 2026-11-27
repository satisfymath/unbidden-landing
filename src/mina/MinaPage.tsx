import { useState } from 'react'
import { useReveal } from '../hooks/useReveal'
import { MinaLive } from './MinaLive'
import { CONTACT_EMAIL, EXAMS, FINDS, HERO, LAB_NOTE, PILOT, STEPS, SYSTEMS, TRUST, VIDEOS } from './content'
import './mina.css'

const shown = VIDEOS.filter((v) => v.youtubeId || import.meta.env.DEV)
const mail = CONTACT_EMAIL ? `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent('Unbidden Mina en nuestra faena')}` : '#contacto'

function Mark({ size = 22 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" aria-hidden="true">
      <path d="M 71.8 27.3 A 36 36 0 1 1 66.9 21.6" fill="none" stroke="currentColor" strokeWidth="6" strokeLinecap="round" />
      <circle cx="75" cy="16.7" r="8" fill="var(--accent)" />
    </svg>
  )
}

function Nav() {
  return (
    <nav className="mnav" aria-label="Principal">
      <a className="mnav__brand" href="#inicio" aria-label="Unbidden Mina, volver al inicio">
        <Mark /> <span className="mnav__word">UNBiDDEN</span> <em>/ mina</em>
      </a>
      <ul className="mnav__links">
        <li><a href="#encuentra">Qué encuentra</a></li>
        <li><a href="#como">Cómo trabaja</a></li>
        <li><a href="#examenes">Pruebas</a></li>
        {shown.length > 0 && <li><a href="#videos">Videos</a></li>}
      </ul>
      <a className="btn btn--primary btn--sm" href="#contacto">Conversemos</a>
    </nav>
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

export function MinaPage() {
  const ref = useReveal<HTMLDivElement>()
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
              {shown.length > 0 && <a className="btn btn--secondary" href="#videos">Ver los videos</a>}
            </div>
            <ul className="msys reveal" data-delay="3" aria-label="Sistemas que lee">
              {SYSTEMS.map((s) => <li key={s}>{s}</li>)}
            </ul>
          </div>
        </header>

        <section id="encuentra" className="section">
          <div className="container">
            <div className="section__head">
              <p className="eyebrow"><span className="eyebrow__n">01</span>Qué encuentra</p>
              <h2 className="h2 reveal">Lo que ningún sistema ve solo.</h2>
              <p className="lede reveal" data-delay="1">Cada sistema ve su parte. Unbidden Mina los cruza: el motor del camión con el despacho, el historiador con el laboratorio, la planta con mantención.</p>
            </div>
            <ul className="mgrid">
              {FINDS.map((f, i) => (
                <li key={f.title} className="tile mcard reveal" data-delay={String(i % 4)}>
                  <span className="eyebrow">{f.area}</span><h3>{f.title}</h3><p>{f.text}</p>
                </li>
              ))}
            </ul>
          </div>
        </section>

        <section id="como" className="section">
          <div className="container">
            <div className="section__head">
              <p className="eyebrow"><span className="eyebrow__n">02</span>Cómo trabaja</p>
              <h2 className="h2 reveal">De los datos a una decisión medida.</h2>
              <p className="lede reveal" data-delay="1">Encontrar no basta: cada hallazgo termina en una prueba que una persona aprueba, y en una medición de lo que pasó.</p>
            </div>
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
            <div className="section__head">
              <p className="eyebrow"><span className="eyebrow__n">03</span>Pruebas</p>
              <h2 className="h2 reveal">Probado en faenas que nunca vio.</h2>
              <p className="lede reveal" data-delay="1">{EXAMS.note}</p>
            </div>
            <div className="mtable reveal" role="region" aria-label="Resultados de los siete exámenes" tabIndex={0}>
              <table>
                <thead><tr><th scope="col"><span className="sr-only">Resultado</span></th>{EXAMS.mines.map((m, i) => <th key={m} scope="col">{m}{EXAMS.blind[i] && <sup>*</sup>}</th>)}</tr></thead>
                <tbody>
                  {EXAMS.rows.map((r) => (
                    <tr key={r.label}><th scope="row">{r.label}</th>{r.values.map((v, i) => <td key={i} className="mono">{v}</td>)}</tr>
                  ))}
                </tbody>
              </table>
              <p className="mtable__foot">* a ciegas: el plugin no se había corrido nunca sobre esa faena.</p>
            </div>
          </div>
        </section>

        {shown.length > 0 && (
          <section id="videos" className="section">
            <div className="container">
              <div className="section__head">
                <p className="eyebrow"><span className="eyebrow__n">04</span>Videos</p>
                <h2 className="h2 reveal">Míralo trabajar.</h2>
                <p className="lede reveal" data-delay="1">Corridas reales, de principio a fin, grabadas en la terminal y en el panel de Unbidden.</p>
              </div>
              <div className="mvids">{shown.map((v) => <Video key={v.key} v={v} />)}</div>
            </div>
          </section>
        )}

        <section id="contacto" className="section mcontact">
          <div className="container">
            <div className="section__head">
              <p className="eyebrow"><span className="eyebrow__n">{shown.length > 0 ? '05' : '04'}</span>Cómo se contrata</p>
              <h2 className="h2 reveal">Un piloto en tu faena.</h2>
              <p className="lede reveal" data-delay="1">Unbidden Mina se contrata por faena. Empieza con un piloto sobre los sistemas que ya tienes.</p>
            </div>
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
          <p>Unbidden Mina es un producto de <a href="/">Unbidden</a>.</p>
        </div>
      </footer>
    </div>
  )
}
