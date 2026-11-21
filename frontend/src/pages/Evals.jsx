import { useCallback, useEffect, useRef, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer, CartesianGrid } from 'recharts'
import { api } from '../api/client.js'
import { Page, Card, Button, Err, Empty, Tag, C, SERIES } from '../ui.jsx'

const isPlain = (v) => v === null || ['number', 'string', 'boolean'].includes(typeof v)
const fmt = (k, v) => {
  if (typeof v === 'boolean') return v ? 'yes' : 'no'
  if (typeof v !== 'number') return String(v)
  if (/latency|_ms$|_s$|threshold|corpus|chunks|^n$/.test(k)) return Number.isInteger(v) ? v : v.toFixed(1)
  if (v <= 1.0001 && v >= -1.0001 && !Number.isInteger(v)) return (v * 100).toFixed(1) + '%'
  if (v === 1 || v === 0) return /false_alarms|wrongly|false_passes|misses|unclear|found_by/.test(k) ? String(v) : (v * 100).toFixed(0) + '%'
  return Number.isInteger(v) ? String(v) : v.toFixed(2)
}
const label = (k) => k.replace(/_/g, ' ').replace(/@/g, ' @').replace(/\bf1\b/i, 'F1').replace(/\bmrr\b/i, 'MRR').replace(/\bndcg\b/i, 'nDCG')

// One tab per component of the product. Each lists the eval suites that test it.
const TABS = [
  { id: 'retrieval', label: 'Retrieval', suites: ['rag_squad', 'rag_gdpr', 'rag_abstention'],
    blurb: 'Does the search find the right passage, and does it refuse when the answer is not in the documents? Public benchmarks (SQuAD v2) and GDPR questions.' },
  { id: 'answers', label: 'Answers', suites: ['rag_generation'],
    blurb: 'Are the written answers correct, cited and faithful to the passages? Uses the local model.' },
  { id: 'modes', label: 'Chat modes', suites: ['rag_modes'],
    blurb: 'What to do when the first search finds nothing good: baseline, ladder, summaries or both. 3 PDFs, 39 questions, router on and off. Takes about 15 minutes on the hosted model.' },
  { id: 'models', label: 'Chat models', suites: ['rag_models'],
    blurb: 'Which model should route and answer: local gemma3:4b, phi4-mini or the hosted model. Routing accuracy, answer quality and speed. A full run takes about an hour on this CPU.' },
  { id: 'compliance', label: 'Compliance', suites: ['compliance'], blurb: 'Eleven real privacy policies against a hand-made answer key: does the checker find what each policy states, with a real quote? Four of the policies were added after the prompts were frozen. Uses the hosted model; takes about 10 minutes.' },
  { id: 'graph', label: 'Graph', suites: ['kg'], blurb: 'Knowledge graph: triples pulled from sentences and entity merging.' },
  { id: 'diligence', label: 'Diligence', suites: ['diligence'], blurb: 'Financial amounts and categories extracted from generated filing paragraphs.' },
]

const loadTab = () => { try { return localStorage.getItem('evals-tab') || 'retrieval' } catch { return 'retrieval' } }

export default function Evals() {
  const [data, setData] = useState(null)
  const [err, setErr] = useState(null)
  const [tab, setTab] = useState(loadTab)
  const [limit, setLimit] = useState('')
  const timer = useRef()

  const load = useCallback(() => api.evals().then((d) => { setData(d); return d }).catch(setErr), [])
  useEffect(() => { load() }, [load])
  useEffect(() => {
    if (!data?.status?.running) return
    timer.current = setTimeout(load, 3000)
    return () => clearTimeout(timer.current)
  }, [data, load])
  const choose = (id) => { setTab(id); try { localStorage.setItem('evals-tab', id) } catch { /* private mode */ } }

  const running = data?.status?.running
  const available = data?.available || []
  const byName = Object.fromEntries((data?.suites || []).map((s) => [s.suite, s]))
  const known = new Set(TABS.flatMap((t) => t.suites))
  const extra = available.filter((a) => !known.has(a.suite)).map((a) => a.suite)          // a suite added later still gets a place
  const tabs = extra.length ? [...TABS, { id: 'other', label: 'Other', suites: extra, blurb: 'Suites not yet assigned to a component.' }] : TABS
  const current = tabs.find((t) => t.id === tab) || tabs[0]
  const inTab = current.suites.map((id) => available.find((a) => a.suite === id)).filter(Boolean)
  const run = async () => {
    setErr(null)
    try { await api.evalsRun(inTab.map((a) => a.suite), limit ? Number(limit) : null); load() } catch (e) { setErr(e) }
  }

  return (
    <Page title="Evaluations" sub="Every number here is produced by the code in backend/evals on public benchmarks or labelled sets, using the same pipeline the app serves. Pick a component, read its results, rerun it after changing a model or a threshold.">
      <div className="tabs">
        {tabs.map((t) => {
          const done = t.suites.filter((s) => byName[s]).length
          return <button key={t.id} className={t.id === current.id ? 'on' : ''} onClick={() => choose(t.id)}>{t.label}{data && <span className="small muted num"> {done}/{t.suites.length}</span>}</button>
        })}
      </div>

      <Card title={current.label} right={running && <span className="row"><i className="spin" /><b className="small">Running {data.status.current}…</b></span>}>
        <p className="small muted" style={{ marginTop: 0 }}>{current.blurb}</p>
        <div className="row">
          <Button busy={running} onClick={run}>Run {inTab.length > 1 ? `these ${inTab.length} suites` : 'this suite'}</Button>
          <input type="number" style={{ width: 150 }} placeholder="Sample limit" value={limit} onChange={(e) => setLimit(e.target.value)} />
          <span className="small muted">A limit makes runs quick; leave empty for the full benchmark.</span>
          {inTab.some((a) => a.needs_llm) && <Tag tone="warn">needs a model</Tag>}
        </div>
        {data?.status?.error && <div className="err" style={{ marginTop: 10 }}>{data.status.error}</div>}
        <Err error={err} />
      </Card>

      <div className="stack" style={{ marginTop: 16 }}>
        {inTab.filter((a) => byName[a.suite]).map((a) => <Suite key={a.suite} s={byName[a.suite]} />)}
        {data && inTab.every((a) => !byName[a.suite]) && <Empty>No results for this component yet. Press the Run button above, or <code>python -m evals.runner {current.suites.join(' ')}</code>.</Empty>}
      </div>
    </Page>
  )
}

function Suite({ s }) {
  const { metrics, tables = {} } = s
  const scalar = Object.entries(metrics).filter(([, v]) => isPlain(v) && String(v).length <= 24)
  const hidden = ['ablation', 'threshold_sweep', ...(tables.answers ? ['answers', 'per_question'] : [])]   // the answer browser replaces the per-question table
  return (
    <Card title={s.title} right={<span className="small muted num">n={s.n} · {s.duration_s}s · {s.ran_at?.slice(0, 16).replace('T', ' ')}</span>}>
      <p className="small muted">{s.dataset}</p>
      <div className="grid g4" style={{ margin: '12px 0' }}>
        {scalar.map(([k, v]) => (
          <div key={k}><div className="num" style={{ fontSize: 22, fontWeight: 600 }}>{fmt(k, v)}</div><div className="stat-label" style={{ marginTop: 2 }}>{label(k)}</div></div>
        ))}
      </div>

      {tables.ablation && <Ablation table={tables.ablation} />}
      {tables.threshold_sweep && <Sweep rows={tables.threshold_sweep} />}
      {tables.modes && <ModeChart rows={tables.modes} />}
      {tables.routing && <ModelCharts routing={tables.routing} full={tables.full_run_both_mode} />}
      {Object.entries(tables).filter(([k]) => !hidden.includes(k)).map(([k, v]) => <Generic key={k} name={k} value={v} />)}
      {tables.answers && <AnswerBrowser items={tables.answers} />}

      {s.notes?.length > 0 && <ul className="small muted" style={{ margin: '12px 0 0', paddingLeft: 18 }}>{s.notes.map((n, i) => <li key={i}>{n}</li>)}</ul>}
    </Card>
  )
}

const SCORES = [['specific_facts', 'Specific facts'], ['whole_topics', 'Whole-document topics'], ['topic_topics', 'Topic questions'],
  ['scoped_clean', 'Stayed in the named document'], ['unanswerable_correct', 'Unanswerable handled right']]
const scoreBars = (rows) => SCORES.filter(([k]) => rows.some((r) => r[k] != null)).map(([k, name]) => <Bar key={k} dataKey={name} fill={SERIES[SCORES.findIndex(([x]) => x === k)]} radius={[2, 2, 0, 0]} />)
const scoreRow = (r, name) => ({ name, ...Object.fromEntries(SCORES.map(([k, n]) => [n, r[k]])) })

function ModeChart({ rows }) {
  const [router, setRouter] = useState('on')
  const data = rows.filter((r) => r.router === router).map((r) => scoreRow(r, `${r.mode} · ${r.latency_p50_s}s`))
  return (
    <div style={{ marginTop: 8 }}>
      <div className="row small" style={{ marginBottom: 6 }}>
        Router:
        {['on', 'off'].map((x) => <span key={x} className={`chip btn-chip ${router === x ? 'on' : ''}`} onClick={() => setRouter(x)}>{x}</span>)}
        <span className="muted">{router === 'off' ? 'imitates a router that sends the question the wrong way' : 'the normal setup'} · label shows median seconds per question</span>
      </div>
      <ResponsiveContainer width="100%" height={230}>
        <BarChart data={data}><CartesianGrid stroke={C.rule} vertical={false} /><XAxis dataKey="name" tick={{ fontWeight: 600 }} /><YAxis domain={[0, 1]} /><Tooltip /><Legend />{scoreBars(rows)}</BarChart>
      </ResponsiveContainer>
    </div>
  )
}

function ModelCharts({ routing, full }) {
  const route = routing.map((r) => ({ name: `${r.model} · ${r.route_p50_s}s`, 'Answerable questions sent to the documents': r.answerable_sent_to_documents }))
  const whole = (full || []).map((r) => scoreRow(r, `${r.model} · ${r.latency_p50_s}s`))
  return (
    <div className="grid g2" style={{ marginTop: 8 }}>
      <div><div className="small muted">Routing: label shows the router's median seconds</div>
        <ResponsiveContainer width="100%" height={230}>
          <BarChart data={route}><CartesianGrid stroke={C.rule} vertical={false} /><XAxis dataKey="name" tick={{ fontWeight: 600 }} /><YAxis domain={[0, 1]} /><Tooltip /><Legend />
            <Bar dataKey="Answerable questions sent to the documents" fill={C.olive} radius={[2, 2, 0, 0]} /></BarChart>
        </ResponsiveContainer></div>
      <div><div className="small muted">Whole chat in mode "both": label shows median seconds per question</div>
        <ResponsiveContainer width="100%" height={230}>
          <BarChart data={whole}><CartesianGrid stroke={C.rule} vertical={false} /><XAxis dataKey="name" tick={{ fontWeight: 600 }} /><YAxis domain={[0, 1]} /><Tooltip /><Legend />{scoreBars(full || [])}</BarChart>
        </ResponsiveContainer></div>
    </div>
  )
}

// One question at a time, every variant's answer side by side: keeps the card short.
function AnswerBrowser({ items }) {
  const [group, setGroup] = useState('all')
  const [id, setId] = useState(items[0]?.id)
  const shown = items.filter((x) => group === 'all' || x.group === group)
  const item = shown.find((x) => x.id === id) || shown[0]
  if (!item) return null
  const pickGroup = (g) => { setGroup(g); const first = items.find((x) => g === 'all' || x.group === g); if (first) setId(first.id) }
  return (
    <div style={{ marginTop: 14 }}>
      <div className="row small" style={{ marginBottom: 8 }}>
        <b>Answers</b>
        {['all', 'specific', 'whole', 'unanswerable'].map((g) => <span key={g} className={`chip btn-chip ${group === g ? 'on' : ''}`} onClick={() => pickGroup(g)}>{g}</span>)}
        <select value={item.id} onChange={(e) => setId(e.target.value)} style={{ maxWidth: 420 }}>
          {shown.map((x) => <option key={x.id} value={x.id}>{x.id} · {x.q.slice(0, 70)}</option>)}
        </select>
      </div>
      <p style={{ margin: '0 0 8px' }}><b>{item.q}</b></p>
      <div className={`grid ${item.variants.length > 4 ? 'g4' : 'g2'}`}>
        {item.variants.map((v) => (
          <div key={v.name} style={{ border: '1px solid var(--rule)', borderRadius: 4, padding: 10 }}>
            <div className="row small" style={{ marginBottom: 4 }}>
              <b>{v.name}</b>
              <Tag tone={v.correct ? 'good' : 'bad'}>{v.correct ? 'right' : 'wrong'}</Tag>
              {v.coverage != null && <span className="num muted">{Math.round(v.coverage * 100)}%</span>}
            </div>
            <div className="small muted num" style={{ marginBottom: 6 }}>{v.refused ? 'refused' : 'answered'} · {v.route} · {v.steps} · {v.s}s</div>
            <div className="small">{v.answer}</div>
          </div>
        ))}
      </div>
    </div>
  )
}

function Ablation({ table }) {
  const names = Object.keys(table)
  const best = (k) => Math.max(...names.map((n) => table[n][k]))
  const cols = Object.keys(table[names[0]])
  const chart = ['recall@1', 'recall@5', 'mrr@10'].filter((k) => cols.includes(k)).map((k) => ({ metric: label(k), ...Object.fromEntries(names.map((n) => [n, table[n][k]])) }))
  return (
    <div style={{ marginTop: 8 }}>
      <div className="grid g2">
        <div className="scroll"><table>
          <thead><tr><th>Config</th>{cols.map((c) => <th key={c} className="num">{label(c)}</th>)}</tr></thead>
          <tbody>{names.map((n) => (
            <tr key={n} className={table[n]['mrr@10'] === best('mrr@10') ? 'best' : ''}>
              <td><b>{n}</b></td>{cols.map((c) => <td key={c} className="num">{c.includes('latency') ? table[n][c] : table[n][c].toFixed(3)}</td>)}
            </tr>))}</tbody>
        </table></div>
        <ResponsiveContainer width="100%" height={230}>
          <BarChart data={chart}><CartesianGrid stroke={C.rule} vertical={false} /><XAxis dataKey="metric" tick={{ fontWeight: 600 }} /><YAxis domain={[0, 1]} /><Tooltip /><Legend />
            {names.map((n, i) => <Bar key={n} dataKey={n} fill={SERIES[i % SERIES.length]} radius={[2, 2, 0, 0]} />)}
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

function Sweep({ rows }) {
  return (
    <ResponsiveContainer width="100%" height={200}>
      <BarChart data={rows}><CartesianGrid stroke={C.rule} vertical={false} /><XAxis dataKey="threshold" /><YAxis domain={[0, 1]} /><Tooltip /><Legend />
        <Bar dataKey="answer_rate_in_corpus" fill={C.olive} /><Bar dataKey="refusal_rate_out_of_corpus" fill={C.clay} /><Bar dataKey="balanced_accuracy" fill={C.mustard} />
      </BarChart>
    </ResponsiveContainer>
  )
}

function Generic({ name, value }) {
  const [open, setOpen] = useState(false)
  let body
  if (Array.isArray(value)) {
    if (!value.length) return null
    const cols = typeof value[0] === 'object' && value[0] !== null ? Object.keys(value[0]) : null
    body = cols ? (
      <div className="scroll"><table><thead><tr>{cols.map((c) => <th key={c}>{label(c)}</th>)}</tr></thead>
        <tbody>{value.map((r, i) => <tr key={i}>{cols.map((c) => <td key={c} className="small">{isPlain(r[c]) ? String(r[c]) : JSON.stringify(r[c])}</td>)}</tr>)}</tbody></table></div>
    ) : <pre className="mono">{JSON.stringify(value, null, 1)}</pre>
  } else if (value && typeof value === 'object' && Object.values(value).every((v) => v && typeof v === 'object' && !Array.isArray(v))) {
    const cols = [...new Set(Object.values(value).flatMap((v) => Object.keys(v).filter((k) => isPlain(v[k]))))]
    body = <table><thead><tr><th />{cols.map((c) => <th key={c} className="num">{label(c)}</th>)}</tr></thead>
      <tbody>{Object.entries(value).map(([k, v]) => <tr key={k}><td><b>{k}</b></td>{cols.map((c) => <td key={c} className="num">{typeof v[c] === 'number' ? (Number.isInteger(v[c]) ? v[c] : v[c].toFixed(3)) : String(v[c] ?? '')}</td>)}</tr>)}</tbody></table>
  } else {
    body = <pre className="mono">{JSON.stringify(value, null, 1)}</pre>
  }
  const isError = /error|miss|spurious|per_question/.test(name)
  return (
    <div style={{ marginTop: 12 }}>
      <button className="btn alt sm" onClick={() => setOpen(!open)}>{open || !isError ? '' : '+ '}{label(name)}</button>
      {(open || !isError) && <div style={{ marginTop: 8 }}>{body}</div>}
    </div>
  )
}
