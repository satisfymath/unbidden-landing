/**
 * Copy of unbidden.cl/mina: Unbidden for mines (contracted by each mine). The product is called Unbidden here, never
 * «Unbidden Mina» (the user's decision, 2026-11-29).
 * Sources: satisfymath/unbidden-mina — the videos' records under demo/video-*, and the seven exams in
 * docs/bench/examen-1/PROTOCOL.md ("Los siete exámenes, lado a lado"). Every number below is from those runs, on
 * laboratory mines; the page says so where it shows one.
 */

/** Where "Conversemos" writes to. Empty: the page shows that it is pending (fill in before publishing). */
export const CONTACT_EMAIL = 'contacto@unbidden.cl'

export const HERO = {
  eyebrow: 'Unbidden · inteligencia para faenas mineras',
  title: ['Tu faena ya tiene los datos.', 'Nadie los está mirando juntos.'],
  lede:
    'Unbidden se conecta en modo solo lectura a los sistemas que la faena ya tiene, encuentra lo que nadie ' +
    'reportó, lo pone en dólares, le propone una prueba a una persona y mide qué pasó después. Corre en la faena: ' +
    'los datos no salen.',
}

export const SYSTEMS = ['Despacho', 'Telemetría de flota', 'Historiador de planta', 'Sala de control', 'Laboratorio químico',
  'Mantención y bodega', 'Combustible', 'Neumáticos', 'Tronadura', 'Informes diarios']

export const FINDS: { area: string; title: string; text: string }[] = [
  { area: 'Flota', title: 'Producción que el despacho no contó', text: 'Camiones que trabajan sin reportar posición: el despacho no ve sus ciclos, el motor sí.' },
  { area: 'Planta', title: 'Cobre que se va al relave', text: 'La dosis de colector bajó y la recuperación del laboratorio cayó con ella, sin que ningún sistema lo avisara.' },
  { area: 'Planta', title: 'El turno que muele menos', text: 'Un turno opera el molino bajo la potencia del otro, todos los días.' },
  { area: 'Mantención', title: 'Detenciones sin aviso', text: 'Paradas del molino que el historiador ve y que mantención nunca registró.' },
  { area: 'Mina', title: 'Tronadura que frena el molino', text: 'Qué tamaño deja cada tronadura y cuánto le cuesta al molino, con la curva medida en la faena.' },
  { area: 'Mina', title: 'Camiones esperando en la pala', text: 'Colas por pala, relevos largos y cuántos camiones conviene mandar a cada circuito.' },
  { area: 'Agua', title: 'El tranque que pierde', text: 'El balance de agua de la laguna contra lo que el proceso devuelve.' },
  { area: 'Embarques', title: 'Concentrado fuera de contrato', text: 'Qué lotes mezclar para que cada embarque cumpla su contrato.' },
]

export const STEPS: { n: string; title: string; text: string }[] = [
  { n: '01', title: 'Se conecta', text: 'Con cuentas de solo lectura: interfaces, bases de datos, OPC UA, MQTT y archivos. No instala nada en los sistemas de la faena ni escribe en ellos.' },
  { n: '02', title: 'Entiende', text: 'Un modelo de lenguaje propone qué es cada tabla e instrumento; Unbidden lo comprueba midiendo los datos. Cuesta centavos de dólar, una vez.' },
  { n: '03', title: 'Encuentra y valora', text: 'Cruza sistemas para ver lo que ninguno ve solo, y lleva cada hallazgo a dólares en un libro de valor, con sus supuestos a la vista.' },
  { n: '04', title: 'Propone una prueba', text: 'Diseña la prueba (con el cambio en unos turnos y sin él en otros) y se la pide a una persona. Nada cambia sin su aprobación.' },
  { n: '05', title: 'Comprueba', text: 'Mide el resultado con los datos que llegan después y lo compara con lo prometido. Lo decidido queda en seguimiento.' },
]

export const TRUST: { title: string; text: string }[] = [
  { title: 'Solo lectura', text: 'Acceso de solo lectura a cada sistema. Nunca escribe en ellos.' },
  { title: 'Los datos no salen', text: 'Corre en un equipo de la faena; puede trabajar con un modelo local.' },
  { title: 'No inventa', text: 'Lo que no está en ningún sistema (una tarifa, una meta, un volumen) se lo pregunta a una persona.' },
  { title: 'Una persona decide', text: 'Cada prueba en la operación se aprueba antes de tocar la faena.' },
  { title: 'Cada cifra con su origen', text: 'Medido o supuesto, y dicho en cada fila del libro de valor.' },
]

/** The seven exams on laboratory mines never used to develop it (the last five blind), as scored and recorded. */
export const EXAMS = {
  mines: ['Llareta', 'Queñoa', 'Tola', 'Chañar', 'Copao', 'Tara', 'Maitén'],
  blind: [false, false, true, true, true, true, true],
  rows: [
    { label: 'Instrumentos clave identificados', values: ['14/14', '14/14', '14/14', '13/14', '14/14', '15/15', '15/15'] },
    { label: 'Problemas de planta', values: ['6/6', '3/3', '3/4', '0/4', '3/4', '0/3', '4/4'] },
    { label: 'Falsas alarmas de planta', values: ['0', '0', '0', '0', '0', '0', '0'] },
    { label: 'Problemas de flota', values: ['—', '5/5', '5/7', '5/6', '1/5', '0/5', '5/5'] },
    { label: 'Problemas de mina', values: ['—', '—', '—', '—', '1/4', '0/8', '8/8'] },
  ],
  note:
    'Faenas de laboratorio, simuladas, que nunca se usaron para desarrollar. Cada examen falló en algo y el puntaje ' +
    'quedó como salió; lo que mostró cada falla se corrigió para el siguiente.',
}

export const PILOT: { title: string; text: string }[] = [
  { title: 'Conversamos', text: 'Qué sistemas tiene la faena, qué preocupa hoy y quién puede dar acceso de solo lectura.' },
  { title: 'Se instala en la faena', text: 'En un equipo de la faena, con cuentas de solo lectura. Los datos no salen.' },
  { title: 'Primeros hallazgos', text: 'Lo que encuentra, con su valor en dólares y las pruebas que propone, revisado con el equipo de la faena.' },
  { title: 'Se decide', text: 'Con lo medido en las pruebas, la faena decide si sigue. Alcance y plazos se acuerdan con cada faena.' },
]

/** The videos. youtubeId empty: the card appears only while developing (the page publishes only the ones with an id). */
export const VIDEOS: { key: string; title: string; minutes: string; lang: 'es' | 'en'; youtubeId: string }[] = [
  { key: 'corto', title: 'Unbidden en 3 minutos', minutes: '2:52', lang: 'es', youtubeId: '' },
  { key: 'valor', title: 'El dinero que la mina no ve', minutes: '3:46', lang: 'es', youtubeId: '' },
  { key: 'flota', title: 'Lo que tu flota ya sabe', minutes: '4:50', lang: 'es', youtubeId: '' },
  { key: 'examen', title: 'Una mina que nunca vio', minutes: '2:16', lang: 'es', youtubeId: '' },
  { key: 'plan', title: '¿Se cumple el plan?', minutes: '3:48', lang: 'es', youtubeId: '' },
  { key: 'preguntar', title: '¿Y si la mina pudiera preguntar?', minutes: '4:03', lang: 'es', youtubeId: '' },
  { key: 'todo', title: 'Todo lo que la mina no ve', minutes: '11:50', lang: 'es', youtubeId: '' },
  { key: 'corto-en', title: 'Unbidden in 3 minutes', minutes: '2:45', lang: 'en', youtubeId: '' },
  { key: 'valor-en', title: "The money the mine doesn't see", minutes: '3:41', lang: 'en', youtubeId: '' },
  { key: 'examen-en', title: 'A mine it had never seen', minutes: '2:11', lang: 'en', youtubeId: '' },
]

export const LAB_NOTE =
  'Los videos y las cifras de esta página vienen de corridas registradas sobre faenas de laboratorio: ningún dato ' +
  'identifica una faena real.'
