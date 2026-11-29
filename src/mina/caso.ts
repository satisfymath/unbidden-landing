/** The numbers of one run (caso.json, built by scripts/mina/caso.py) and how the page writes them. */
import caso from './caso.json'

export const CASO = caso
export const RESUMEN = caso.resumen
export const nf = (v: number, d = 0) => v.toLocaleString('es-CL', { minimumFractionDigits: d, maximumFractionDigits: d })
export const usd = (v: number) => (v >= 1e6 ? `US$ ${nf(v / 1e6, 1)} M` : v >= 1000 ? `US$ ${nf(v / 1000)} mil` : `US$ ${nf(v)}`)
