import { useEffect, useRef, useState, useCallback } from 'react'
import { Trash2, Upload } from 'lucide-react'
import { api } from '../api/client.js'
import { Page, Card, Button, Err, Empty, Tag, Markdown, useAsync, fixed } from '../ui.jsx'

export default function Rag() {
  const [stats, setStats] = useState(null)
  const [q, setQ] = useState('')
  const [history, setHistory] = useState([])
  const [flash, setFlash] = useState('')
  const file = useRef()

  const [saved, setSaved] = useState({ summary: '', turns: [] })

  const refresh = useCallback(() => api.ragStats().then(setStats).catch(() => {}), [])
  useEffect(() => { refresh() }, [refresh])
  useEffect(() => { api.ragMemory('ui').then(setSaved).catch(() => {}) }, [])

  const clearMemory = async () => {
    if (!window.confirm('Are you sure you want to clear memory? The chat history and what the assistant remembers about this conversation will be deleted. Your documents stay.')) return
    await api.ragReset()
    setHistory([]); setSaved({ summary: '', turns: [] })
  }

  const [ing, ingest] = useAsync(useCallback(async (fn) => { const r = await fn(); setFlash(r.message); refresh(); return r }, [refresh]))
  const [ask, runAsk] = useAsync(useCallback((b) => api.ragQuery(b), []))

  const submit = async (e) => {
    e.preventDefault()
    if (!q.trim()) return
    const res = await runAsk({ query: q, session_id: 'ui', top_k: 5 })
    if (res) { setHistory((h) => [{ q, res }, ...h]); setQ(''); api.ragMemory('ui').then(setSaved).catch(() => {}) }
  }

  return (
    <Page title="Knowledge RAG" sub="Ask questions over your own documents. Retrieval is BM25 + dense vectors fused with RRF, then reranked. Answers cite numbered passages, and unsupported questions are refused.">
      <div className="split">
        <div className="stack">
          <Card title="Knowledge base" right={stats && <span className="num small">{stats.total_chunks} chunks</span>}>
            {stats?.sources?.length ? stats.sources.map((s) => (
              <div className="kv" key={s}><span>{s}</span>
                <button className="btn alt sm" title="Remove" onClick={async () => { await api.ragDelete(s); refresh() }}><Trash2 size={13} /></button>
              </div>
            )) : <Empty>Nothing indexed yet</Empty>}
          </Card>

          <Card title="Add documents">
            <p className="small muted" style={{ marginBottom: 10 }}>PDF, TXT or MD. Re-uploading an unchanged file adds nothing.</p>
            <input ref={file} type="file" accept=".txt,.md,.pdf" multiple hidden
              onChange={async (e) => {
                for (const f of [...e.target.files]) await ingest(() => api.ragIngestFile(f))
                e.target.value = ''
              }} />
            <Button busy={ing.busy} onClick={() => file.current.click()}><Upload size={15} />Upload files</Button>
            {flash && <p className="small muted" style={{ marginTop: 10 }}>{flash}</p>}
            <Err error={ing.error} />
          </Card>
        </div>

        <div className="stack">
          <Card>
            <form onSubmit={submit} className="row" style={{ flexWrap: 'nowrap' }}>
              <input type="text" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Ask a question about your documents…" />
              <Button busy={ask.busy} disabled={q.trim().length < 1}>Ask</Button>
            </form>
            <Err error={ask.error} />
          </Card>

          <div className="row sp small muted">
            <span>{saved.turns.length ? `Chat memory is saved (${saved.turns.length} recent ${saved.turns.length === 1 ? 'turn' : 'turns'}${saved.summary ? ' + a summary of older ones' : ''}).` : 'No saved chat memory.'}</span>
            <button className="btn alt sm" onClick={clearMemory}>Clear memory</button>
          </div>
          <ActivityLog refreshKey={history.length} />
          {history.length === 0 && saved.turns.length === 0 && <Empty>Index a document, then ask something it answers — and something it doesn't.</Empty>}
          {history.map(({ q, res }, i) => <Answer key={i} q={q} res={res} />)}
          {saved.turns.slice(0, Math.max(0, saved.turns.length - history.length)).reverse().map((t, i) => (
            <Card key={`saved-${i}`} title={t.q} right={<span className="small muted">earlier</span>}><div className="answer"><Markdown text={t.a} /></div></Card>
          ))}
        </div>
      </div>
    </Page>
  )
}

// What the chat did for recent messages: route, search steps, refusals, model calls, time. Private: it keeps the start of each question.
function ActivityLog({ refreshKey }) {
  const [open, setOpen] = useState(false)
  const [rows, setRows] = useState([])
  useEffect(() => { if (open) api.ragLog(30).then((r) => setRows(r.entries)).catch(() => {}) }, [open, refreshKey])
  const clear = async () => { await api.ragLogClear(); setRows([]) }
  return (
    <div className="small">
      <button className="btn alt sm" onClick={() => setOpen(!open)}>{open ? 'Hide activity log' : 'Show activity log'}</button>
      {open && (
        <Card title="Activity log" right={<button className="btn alt sm" onClick={clear}>Clear log</button>}>
          {rows.length === 0 ? <Empty>Nothing logged yet</Empty> : (
            <table className="small" style={{ width: '100%' }}>
              <thead><tr><th align="left">Question</th><th align="left">Route</th><th align="left">Steps</th><th align="left">Result</th><th align="right">Calls</th><th align="right">Seconds</th></tr></thead>
              <tbody>{rows.map((r, i) => (
                <tr key={i}><td>{r.question}</td><td>{r.route}</td><td>{(r.steps || []).join(' → ')}</td>
                  <td>{r.abstained ? 'refused' : 'answered'}</td><td align="right" className="num">{r.llm_calls}</td><td align="right" className="num">{fixed(r.total_ms / 1000, 1)}</td></tr>
              ))}</tbody>
            </table>
          )}
          <p className="muted" style={{ marginTop: 8 }}>The log keeps the first 200 characters of each question and the newest 500 messages.</p>
        </Card>
      )}
    </div>
  )
}

function Answer({ q, res }) {
  const [open, setOpen] = useState(() => new Set())
  const toggle = (id) => setOpen((o) => { const n = new Set(o); n.has(id) ? n.delete(id) : n.add(id); return n })
  const all = res.sources.length > 0 && open.size === res.sources.length
  return (
    <Card title={q} right={<span className="small muted num">{res.route === 'chat' ? `${res.processing_time_ms} ms` : `${res.processing_time_ms} ms · router ${res.route_ms} ms · retrieval ${res.retrieval_ms} ms`}</span>}>
      <div className="row" style={{ marginBottom: 8 }}>
        {res.route === 'chat' ? <Tag fill>Chat</Tag>
          : res.abstained ? <Tag tone="warn" fill>Not answerable from documents</Tag>
          : res.route === 'overview' ? <Tag tone="good" fill>Overview of the document</Tag>
          : res.route === 'multi_part' ? <Tag tone="good" fill>{res.parts.length} questions answered</Tag>
          : res.route === 'topic' ? <Tag tone="good" fill>Topic across the documents</Tag>
          : <Tag tone="good" fill>Grounded</Tag>}
        {res.scope?.length > 0 && <span className="small muted">Searched only in: {res.scope.join(', ')}</span>}
        {res.steps?.includes('recheck') && <span className="small muted">This looked like small talk, but it matched a passage, so it was answered from the documents.</span>}
        {res.rewritten && <span className="small muted">Searched as: “{res.rewritten}”</span>}
        {res.steps?.includes('wide') ? <span className="small muted">First searches found little, so this answer uses excerpts from across the document.</span>
          : res.steps?.includes('rewrite') && <span className="small muted">First search found little, so the question was reworded and searched again.</span>}
      </div>
      {res.route === 'multi_part' && res.parts.length > 0 && (
        <ol className="small muted" style={{ margin: '0 0 8px 18px' }}>{res.parts.map((p, i) => <li key={i}>{p}</li>)}</ol>
      )}
      <div className="answer"><Markdown text={res.answer} /></div>
      {res.sources.length > 0 && (
        <div style={{ marginTop: 12 }}>
          <span className="small muted">{res.abstained ? 'Closest passages (none relevant enough to answer from): ' : res.route === 'overview' ? 'Excerpts sampled across the document — click to open or close: ' : 'Sources — click to open or close: '}</span>
          {res.sources.map((s) => (
            <span key={s.id} className={`chip btn-chip ${open.has(s.id) ? 'on' : res.cited.includes(s.id) ? 'cite' : ''}`}
              title={res.route === 'overview' ? s.source : `${s.source} · score ${fixed(s.score, 2)}`} onClick={() => toggle(s.id)}>
              [{s.id}]{res.cited.includes(s.id) ? ' ✓' : ''}
            </span>
          ))}
          <button className="btn alt sm" onClick={() => setOpen(all ? new Set() : new Set(res.sources.map((s) => s.id)))}>{all ? 'Hide all' : 'Show all'}</button>
        </div>
      )}
      {res.sources.filter((s) => open.has(s.id)).map((s) => (
        <div key={s.id} className="quote" style={{ borderLeftColor: res.cited.includes(s.id) ? '#5f6d1f' : '#cdbd9a' }}>
          <div className="row sp small">
            <b>[{s.id}] {s.source}{s.kind === 'summary' ? ' · summary' : ''}{res.cited.includes(s.id) ? ' · cited' : ''}</b>
            <span className="row">{res.route !== 'overview' && <span className="num muted">score {fixed(s.score, 2)}</span>}
              <button className="btn alt sm" title="Close" onClick={() => toggle(s.id)}>✕</button></span>
          </div>
          <div className="small">{s.text}</div>
        </div>
      ))}
    </Card>
  )
}
