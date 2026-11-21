import { useRef, useState, useCallback, useEffect } from 'react'
import { Upload, X } from 'lucide-react'
import { api } from '../api/client.js'
import { Page, Card, Field, Button, Err, Empty, Tag, Stat, useAsync, C } from '../ui.jsx'

const VERDICT = { Proceed: C.olive, Caution: C.mustard, Decline: C.clay }
const SEV = { CRITICAL: 'bad', HIGH: 'bad', MEDIUM: 'warn', LOW: 'mute' }
const VERDICT_TAG = { Proceed: 'good', Caution: 'warn', Decline: 'bad' }
const IDLE = { busy: false, error: null, data: null }
const when = (iso) => (iso ? new Date(iso).toLocaleString() : '')

export default function Diligence() {
  const [file, setFile] = useState(null)
  const [query, setQuery] = useState('Identify key financial risks and obligations')
  const [res, run, setRes] = useAsync(useCallback((f, q) => api.diligence(f, q), []))
  const [op, openRun, setOp] = useAsync(useCallback((id) => api.diligenceRun(id), []))
  const [runs, setRuns] = useState([])
  const pick = useRef()
  const opened = op.data                                   // a saved run the user clicked
  const d = opened ? opened.result : res.data              // what the page shows
  const shownId = opened ? opened.id : res.data?.run_id
  const ent = d?.extracted_entities || {}

  const refresh = useCallback(() => api.diligenceRuns().then(setRuns).catch(() => {}), [])
  useEffect(() => { refresh() }, [refresh])

  const analyse = async () => {
    setOp(IDLE)
    if (await run(file, query)) refresh()
  }
  const remove = async (e, r) => {
    e.stopPropagation()
    if (!window.confirm(`Are you sure you want to delete this?\n\n${r.filename}`)) return
    await api.diligenceDelete(r.id)
    if (shownId === r.id) { setOp(IDLE); setRes(IDLE) }       // a deleted run leaves the page too
    refresh()
  }

  return (
    <Page title="Due Diligence" sub="Upload an annual report. The filing is searched by topic and the model must quote it for every figure and risk; quotes are checked against the text, and the summary and verdict are built by rules from what passed.">
      <Card>
        <div className="row" style={{ alignItems: 'flex-end' }}>
          <div style={{ flex: 1, minWidth: 260 }}><Field label="Focus"><input type="text" value={query} onChange={(e) => setQuery(e.target.value)} /></Field></div>
          <input ref={pick} type="file" accept=".pdf" hidden onChange={(e) => setFile(e.target.files[0] || null)} />
          <Button className="alt" style={{ marginBottom: 12 }} onClick={() => pick.current.click()}><Upload size={15} />{file ? file.name : 'Choose PDF'}</Button>
          <Button style={{ marginBottom: 12 }} busy={res.busy} disabled={!file} onClick={analyse}>Analyse</Button>
        </div>
        <Err error={res.error} />
      </Card>

      <Card title="Saved runs" right={<span className="num small">{runs.length}</span>} style={{ marginTop: 16 }}>
        {runs.length ? runs.map((r) => (
          <div className="kv" key={r.id} onClick={() => openRun(r.id)} title="Open this run"
            style={{ cursor: 'pointer', ...(r.id === shownId ? { background: C.sand } : {}) }}>
            <span><b>{r.filename}</b><span className="small muted"> · {when(r.created_at)} · {r.risks} risks</span>
              <div className="small muted">Focus: {r.query}</div></span>
            <span className="row" style={{ gap: 8, alignItems: 'center' }}>
              <Tag tone={VERDICT_TAG[r.verdict] || 'mute'}>{r.verdict || '—'}</Tag>
              <button className="btn alt sm" title="Delete this run" onClick={(e) => remove(e, r)}><X size={13} /></button>
            </span>
          </div>
        )) : <Empty>No saved runs yet. Every analysis is saved here.</Empty>}
        <Err error={op.error} />
      </Card>

      {!d && !res.busy && !op.busy && <div style={{ marginTop: 16 }}><Empty>Choose a PDF to analyse, or open a saved run.</Empty></div>}
      {d && (
        <div className="stack" style={{ marginTop: 16 }}>
          {opened && <p className="small muted">Saved run: <b>{opened.filename}</b> · {when(opened.created_at)} · focus: {opened.query}</p>}
          <Card>
            <div className="grid g4">
              <Stat value={d.verdict} label="Verdict" tone={VERDICT[d.verdict]} />
              <Stat value={d.verification?.claims ? `${d.verification.verified}/${d.verification.claims}` : '—'} label="Claims verified" />
              <Stat value={d.verification?.filing_chars ? Math.round((d.verification.evidence_chars / d.verification.filing_chars) * 100) + '%' : '—'} label="Of the filing read" />
              <Stat value={d.risks.length} label="Risks" />
            </div>
            {d.verdict_reasoning && <p style={{ marginTop: 14 }}>{d.verdict_reasoning}</p>}
            <p className="small muted" style={{ marginTop: 10 }}>
              Every figure and risk below was quoted from the filing and checked against it; claims that failed the check were dropped. Confidence {Math.round(d.confidence_score * 100)}%
              is the share that passed, weighed with how many topics found evidence. The summary and verdict are written by rules from the checked figures, not by the model.
            </p>
          </Card>

          <div className="grid g2">
            <Card title="Summary"><p>{d.summary}</p></Card>
            <Card title="Worst case"><p>{d.worst_case_scenario}</p></Card>
          </div>

          {d.facts?.length > 0 && (
            <Card title="Verified figures" right={<span className="num small">{d.facts.length}</span>}>
              <p className="small muted" style={{ marginBottom: 8 }}>Each was copied from the filing. Hover a row to see the sentence it came from. Figures in a table "in thousands" are shown as printed.</p>
              <table>
                <thead><tr><th>Item</th><th>Value</th><th>Period</th><th>Section</th></tr></thead>
                <tbody>{d.facts.map((f, i) => (
                  <tr key={i} title={f.quote}><td>{f.label}</td><td className="num">{f.value}</td><td className="small">{f.period}</td><td className="small muted">{f.section}</td></tr>
                ))}</tbody>
              </table>
            </Card>
          )}

          <Card title="Amounts found by pattern (not checked)">
            <div className="grid g4">
              {['revenue', 'debt', 'liabilities', 'costs'].map((k) => (
                <div key={k}><div className="stat-label" style={{ marginTop: 0 }}>{k}</div>{(ent[k] || []).length ? ent[k].map((v, i) => <div key={i} className="num">{v}</div>) : <span className="muted small">none found</span>}</div>
              ))}
            </div>
          </Card>

          <Card title="Risks (ranked)">
            <table>
              <thead><tr><th>Severity</th><th>Risk</th><th>Evidence</th><th>Recommendation</th></tr></thead>
              <tbody>{d.risks.map((r, i) => (
                <tr key={i}><td><Tag tone={SEV[r.severity] || 'mute'} fill={r.severity === 'CRITICAL' || r.severity === 'HIGH'}>{r.severity}</Tag></td>
                  <td><b>{r.risk}</b><div className="small muted">{r.category}</div></td>
                  <td className="small">{r.evidence}</td><td className="small">{r.recommendation}</td></tr>
              ))}</tbody>
            </table>
          </Card>
        </div>
      )}
    </Page>
  )
}
