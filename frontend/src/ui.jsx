import { useState, useCallback } from 'react'

export const C = { ink: '#2a1f14', brown: '#6b4423', mustard: '#c4931f', olive: '#5f6d1f', olive2: '#8a9a3b', clay: '#a8481f', sand: '#e3d3ae', rule: '#cdbd9a' }
export const SERIES = [C.brown, C.olive, C.mustard, C.clay, C.olive2, '#8c6a3c']

export function Page({ title, children, sub }) {
  return (
    <div className="page">
      <div className="page-head"><h1>{title}</h1>{sub && <p>{sub}</p>}</div>
      {children}
    </div>
  )
}

export const Card = ({ title, right, children, style }) => (
  <section className="card" style={style}>
    {(title || right) && <div className="card-title"><h3>{title}</h3>{right}</div>}
    {children}
  </section>
)

export const Field = ({ label, children }) => <label className="field"><span>{label}</span>{children}</label>

export function Button({ busy, children, ...p }) {
  return <button className={`btn ${p.className || ''}`} {...p} disabled={busy || p.disabled}>{busy && <i className="spin" />}{children}</button>
}

export const Err = ({ error }) => (error ? <div className="err">{String(error.message || error)}</div> : null)
export const Empty = ({ children }) => <div className="empty">{children}</div>

export const Stat = ({ value, label, tone }) => (
  <div><div className="big" style={{ ...(tone ? { color: tone } : {}), ...(String(value).length > 6 ? { fontSize: 28, lineHeight: "44px" } : {}) }}>{value}</div><div className="stat-label">{label}</div></div>
)

export const Tag = ({ tone = 'mute', fill, children }) => <span className={`tag ${fill ? 'fill-' : ''}${tone}`}>{children}</span>

export function SplitBar({ pos = 0, neg = 0, neu }) {
  const n = neu ?? Math.max(0, 100 - pos - neg)
  return <div className="bar" title={`${pos}% positive · ${neg}% negative · ${n}% neutral`}><i className="pos" style={{ width: `${pos}%` }} /><i className="neu" style={{ width: `${n}%` }} /><i className="neg" style={{ width: `${neg}%` }} /></div>
}

export const Meter = ({ value, max = 1 }) => <div className="bar"><i className="m" style={{ width: `${Math.min(100, (value / max) * 100)}%` }} /></div>

export const pct = (x, d = 1) => (x == null ? '—' : `${(x * 100).toFixed(d)}%`)
export const fixed = (x, d = 3) => (x == null ? '—' : Number(x).toFixed(d))

/** Run an async fn with loading / error / data state. */
export function useAsync(fn) {
  const [state, set] = useState({ busy: false, error: null, data: null })
  const run = useCallback(async (...args) => {
    set((s) => ({ ...s, busy: true, error: null }))
    try { const data = await fn(...args); set({ busy: false, error: null, data }); return data }
    catch (error) { set((s) => ({ ...s, busy: false, error })); return null }
  }, [fn])
  return [state, run, set]
}

export const lines = (s) => s.split(/\r?\n/).map((l) => l.trim()).filter(Boolean)

// Small, safe Markdown for model answers: **bold**, bullet and numbered lists, paragraphs. No HTML is ever injected.
const isDigits = (s) => s.length > 0 && [...s].every((c) => c >= '0' && c <= '9')

function inline(text) {
  const parts = text.split('**')
  if (parts.length % 2 === 0) parts.splice(-2, 2, `${parts.at(-2)}**${parts.at(-1)}`)   // unmatched ** stays as text
  return parts.map((p, i) => (i % 2 ? <strong key={i}>{p}</strong> : p))
}

export function Markdown({ text }) {
  const blocks = []
  let list = null
  const flush = () => { list = null }
  for (const raw of String(text || '').split('\n')) {
    const t = raw.trim()
    if (!t) { flush(); continue }
    const dot = t.indexOf('. ')
    const kind = t.startsWith('* ') || t.startsWith('- ') ? 'ul' : dot > 0 && isDigits(t.slice(0, dot)) ? 'ol' : null
    if (kind) {
      const body = kind === 'ul' ? t.slice(2) : t.slice(dot + 2)
      if (!list || list.kind !== kind) { list = { kind, items: [] }; blocks.push(list) }
      list.items.push(body)
    } else {
      flush()
      const heading = t.startsWith('#')
      blocks.push({ kind: 'p', text: heading ? t.replace(/^#+\s*/, '') : t, heading })
    }
  }
  return (
    <div className="md">
      {blocks.map((b, i) => b.kind === 'p'
        ? <p key={i}>{b.heading ? <strong>{inline(b.text)}</strong> : inline(b.text)}</p>
        : b.kind === 'ul'
          ? <ul key={i}>{b.items.map((x, j) => <li key={j}>{inline(x)}</li>)}</ul>
          : <ol key={i}>{b.items.map((x, j) => <li key={j}>{inline(x)}</li>)}</ol>)}
    </div>
  )
}
