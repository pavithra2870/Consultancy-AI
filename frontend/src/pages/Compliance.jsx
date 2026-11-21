import { useState, useCallback, useRef, useEffect } from 'react'
import { Upload, X } from 'lucide-react'
import { api } from '../api/client.js'
import { Page, Card, Field, Button, Err, Empty, Tag, Stat, useAsync, C } from '../ui.jsx'

const SAMPLE = `Acme Privacy Policy
Acme Ltd is the data controller of your personal data. You can write to us at privacy@acme.example or contact our Data Protection Officer at dpo@acme.example.
We use your personal data to provide the service, to prevent fraud and, where you agree, to send you marketing. Our legal bases are the performance of our contract with you, our legitimate interests and your consent.
We share personal data with payment providers, cloud hosting providers and our group companies. We transfer data to the United States under the EU Standard Contractual Clauses.
We keep your personal data for as long as your account is open and for up to 12 months afterwards.
You can ask us to access, correct, delete, restrict or port your personal data and to object to our processing. You can withdraw your consent at any time. You have the right to complain to your local data protection authority.
We do not sell your personal information and we do not make automated decisions that have legal effects on you.
Last updated: 3 March 2026.`

const STATUS = { disclosed: ['good', 'Disclosed'], unclear: ['warn', 'Needs review'], not_found: ['mute', 'Not found'] }
const IDLE = { busy: false, error: null, data: null }
const when = (iso) => (iso ? new Date(iso).toLocaleString() : '')

function ItemRow({ it }) {
  const [tone, text] = STATUS[it.status]
  return (
    <div style={{ padding: '10px 0', borderTop: `1px solid ${C.rule}` }}>
      <div className="row" style={{ justifyContent: 'space-between', alignItems: 'baseline' }}>
        <span><b>{it.title}</b> <span className="small muted">· {it.citation}</span></span>
        <Tag tone={tone} fill={it.status === 'disclosed'}>{text}</Tag>
      </div>
      {it.quote
        ? <div className="quote small" style={{ marginTop: 6 }}>“{it.quote}”</div>
        : <div className="small muted" style={{ marginTop: 4 }}>No passage in the policy states this.</div>}
      {it.status === 'unclear' && <div className="small muted" style={{ marginTop: 4 }}>The two checks disagreed on whether this passage states it. A person should read it.</div>}
      {it.rejected_quote && <div className="small muted" style={{ marginTop: 4 }}>A passage was offered but did not prove it: “{it.rejected_quote.slice(0, 220)}{it.rejected_quote.length > 220 ? '…' : ''}”</div>}
      {it.found_by === 'targeted search' && <div className="small muted" style={{ marginTop: 4 }}>Found by a targeted search of the policy.</div>}
    </div>
  )
}

function Regulation({ reg }) {
  return (
    <Card title={reg.name} right={<span className="small muted">{reg.regulation}</span>}>
      {reg.error
        ? <div className="err">{reg.error}</div>
        : <>
          <div className="grid g3" style={{ marginBottom: 8 }}>
            <Stat value={reg.disclosed} label="Disclosed" tone={C.olive} />
            <Stat value={reg.unclear} label="Needs review" tone={C.mustard} />
            <Stat value={reg.not_found} label="Not found" />
          </div>
          {reg.items.map((it) => <ItemRow key={it.id} it={it} />)}
        </>}
    </Card>
  )
}

export default function Compliance() {
  const [doc, setDoc] = useState(SAMPLE)
  const [regs, setRegs] = useState(['GDPR', 'CCPA'])
  const [file, setFile] = useState(null)
  const fileRef = useRef()
  const [res, run, setRes] = useAsync(useCallback((b) => (b.file ? api.complianceFile(b.file, b.regulations) : api.compliance(b)), []))
  const [op, openRun, setOp] = useAsync(useCallback((id) => api.complianceRun(id), []))
  const [runs, setRuns] = useState([])
  const opened = op.data                                   // a saved run the user clicked
  const d = opened ? opened.result : res.data              // what the page shows
  const shownId = opened ? opened.id : res.data?.run_id

  const refresh = useCallback(() => api.complianceRuns().then(setRuns).catch(() => {}), [])
  useEffect(() => { refresh() }, [refresh])

  const toggle = (r) => setRegs((x) => (x.includes(r) ? x.filter((y) => y !== r) : [...x, r]))
  const check = async () => {
    setOp(IDLE)
    if (await run(file ? { file, regulations: regs } : { document: doc, regulations: regs })) refresh()
  }
  const remove = async (e, r) => {
    e.stopPropagation()
    if (!window.confirm(`Are you sure you want to delete this?\n\n${r.filename}`)) return
    await api.complianceDelete(r.id)
    if (shownId === r.id) { setOp(IDLE); setRes(IDLE) }       // a deleted run leaves the page too
    refresh()
  }

  return (
    <Page title="Compliance" sub="Finds what a privacy policy states for each GDPR Article 13 and CCPA item and shows the exact passage. Every passage is checked against the policy text and judged twice; items the two judgements disagree on are marked for review. It reads what the policy says, not what the company does.">
      <Card title="Saved runs" right={<span className="num small">{runs.length}</span>}>
        {runs.length ? runs.map((r) => (
          <div className="kv" key={r.id} onClick={() => openRun(r.id)} title="Open this run"
            style={{ cursor: 'pointer', ...(r.id === shownId ? { background: C.sand } : {}) }}>
            <span><b>{r.filename}</b><span className="small muted"> · {when(r.created_at)}</span>
              <div className="small muted">{r.regulations.map((x) => `${x.regulation}: ${x.disclosed} disclosed, ${x.unclear} to review, ${x.not_found} not found`).join(' · ')}</div></span>
            <button className="btn alt sm" title="Delete this run" onClick={(e) => remove(e, r)}><X size={13} /></button>
          </div>
        )) : <Empty>No saved runs yet. Every check is saved here.</Empty>}
      </Card>

      <div className="split" style={{ gridTemplateColumns: '420px minmax(0,1fr)', marginTop: 16 }}>
        <Card title="Policy document">
          <input ref={fileRef} type="file" accept=".pdf,.txt,.md" hidden onChange={(e) => setFile(e.target.files[0] || null)} />
          <div className="row" style={{ marginBottom: 12 }}>
            <Button className="alt" onClick={() => fileRef.current.click()}><Upload size={15} />Upload PDF / TXT</Button>
            {file && <span className="small"><b>{file.name}</b> <button className="btn alt sm" onClick={() => { setFile(null); fileRef.current.value = '' }}>✕</button></span>}
          </div>
          {file
            ? <p className="small muted" style={{ marginBottom: 12 }}>The uploaded file will be checked instead of the text below.</p>
            : <Field label="Or paste text"><textarea style={{ minHeight: 240 }} value={doc} onChange={(e) => setDoc(e.target.value)} /></Field>}
          <div className="row" style={{ marginBottom: 12 }}>
            {['GDPR', 'CCPA'].map((r) => <label className="check" key={r}><input type="checkbox" checked={regs.includes(r)} onChange={() => toggle(r)} />{r}</label>)}
          </div>
          <div><Button busy={res.busy} disabled={(!file && doc.trim().length < 20) || !regs.length} onClick={check}>Check policy</Button></div>
          <p className="small muted" style={{ marginTop: 10 }}>Takes about 30 to 60 seconds. With the hosted model switched on in the settings, the policy text is sent to that service.</p>
          <Err error={res.error || op.error} />
        </Card>

        <div className="stack">
          {!d && !res.busy && <Empty>Paste a policy or upload one, then run the check.</Empty>}
          {d && <>
            {d.truncated && <div className="err">The policy is very long: only its first 150,000 characters were read in the first pass. The targeted search still covers all of it.</div>}
            {d.regulations.map((reg) => <Regulation key={reg.regulation} reg={reg} />)}
            <p className="small muted">{Math.round(d.processing_time_ms / 1000)} s · {d.document_chars.toLocaleString()} characters read.</p>
          </>}
        </div>
      </div>
    </Page>
  )
}
