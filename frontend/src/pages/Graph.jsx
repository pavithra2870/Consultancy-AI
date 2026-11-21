import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import ForceGraph2D from 'react-force-graph-2d'
import { Upload, X, Download } from 'lucide-react'
import { api } from '../api/client.js'
import { Page, Card, Field, Button, Err, Empty, Tag, useAsync, C } from '../ui.jsx'

const CAT = {
  ACQUISITION: { label: 'Acquisition', color: C.clay },
  INVESTMENT: { label: 'Investment', color: C.mustard },
  PARTNERSHIP: { label: 'Partnership', color: C.olive },
  COMPETITION: { label: 'Competition', color: '#7a2e1d' },
  SUPPLY: { label: 'Supply', color: C.brown },
  LEADERSHIP: { label: 'Leadership', color: '#8c6a3c' },
  LAUNCH: { label: 'Launch', color: C.olive2 },
  OTHER: { label: 'Other', color: '#b9a883' },
}
const GROUPS = {
  Companies: ['ORG', 'ENTITY'], People: ['PERSON'], Products: ['PRODUCT', 'WORK_OF_ART'],
  Places: ['GPE', 'LOC', 'FAC'], Other: ['NORP', 'EVENT', 'LAW', 'CONCEPT'],
}
const DEFAULT_GROUPS = ['Companies', 'People', 'Products', 'Places']
const PALETTE = [C.brown, C.olive, C.mustard, C.clay, C.olive2, '#8c6a3c', '#4f5a1a', '#b88a3a']
const SUMMARY = [
  ['acquired', 'Acquired'], ['acquired_by', 'Acquired by'], ['investments', 'Invested in'], ['investors', 'Investors'],
  ['partners', 'Partners'], ['competitors', 'Competitors'], ['customers', 'Customers'], ['suppliers', 'Suppliers'],
  ['people', 'Key people'], ['launches', 'Launched'],
]
const EXAMPLES = ['Who did Microsoft acquire?', 'Who competes with Apple?', 'What acquisitions happened in 2018?', 'How is Nvidia connected to Google?']
const sid = (x) => x?.id ?? x
const fmtDeal = (d) => [d.year, d.amount].filter(Boolean).join(' · ')

export default function Graph() {
  const [gid, setGid] = useState('')
  const [newName, setNewName] = useState('')
  const [graphs, setGraphs] = useState([])
  const [facets, setFacets] = useState(null)
  const [groups, setGroups] = useState(DEFAULT_GROUPS)
  const [cats, setCats] = useState([])
  const [doc, setDoc] = useState('')
  const [repeated, setRepeated] = useState(false)
  const [data, setData] = useState(null)
  const [sel, setSel] = useState(null)
  const [tab, setTab] = useState('graph')
  const [msg, setMsg] = useState('')
  const [ver, setVer] = useState(0)
  const [profile, setProfile] = useState(null)
  const [deals, setDeals] = useState([])
  const [dealCat, setDealCat] = useState('')
  const [changes, setChanges] = useState(null)
  const [changeDoc, setChangeDoc] = useState('')
  const [question, setQuestion] = useState('')
  const [asked, setAsked] = useState(null)
  const [query, setQuery] = useState('')
  const [hits, setHits] = useState([])
  const [pathQ, setPathQ] = useState({ a: '', b: '' })
  const [path, setPath] = useState(null)
  const box = useRef(); const fg = useRef(); const file = useRef()
  const [width, setWidth] = useState(700)
  const [op, run] = useAsync(useCallback(async (fn) => fn(), []))

  const types = useMemo(() => (groups.length === Object.keys(GROUPS).length ? '' : groups.flatMap((g) => GROUPS[g]).join(',')), [groups])
  const filters = useMemo(() => ({ types, categories: cats.join(','), doc, min_support: repeated ? 2 : 1 }), [types, cats, doc, repeated])

  const refreshList = useCallback(() => api.kgList().then((l) => { setGraphs(l); return l }).catch(() => []), [])
  useEffect(() => { refreshList().then((l) => { if (l.length && !gid) setGid(l[0].graph_id) }) }, [refreshList])  // eslint-disable-line
  useEffect(() => { const f = () => box.current && setWidth(box.current.clientWidth); f(); window.addEventListener('resize', f); return () => window.removeEventListener('resize', f) }, [tab])

  // everything below follows the active workspace, the filters and a version counter bumped after each change
  useEffect(() => {
    if (!gid || !graphs.find((g) => g.graph_id === gid)) { setData(null); setFacets(null); return }
    api.kgGet(gid, filters).then((g) => { setData(g); setPath(null); setTimeout(() => fg.current?.zoomToFit(400, 40), 600) }).catch(() => setData(null))
  }, [gid, filters, ver, graphs])
  useEffect(() => { if (gid && graphs.find((g) => g.graph_id === gid)) api.kgFacets(gid).then(setFacets).catch(() => {}) }, [gid, ver, graphs])
  useEffect(() => { if (gid && tab === 'deals') api.kgDeals(gid, dealCat, doc).then(setDeals).catch(() => setDeals([])) }, [gid, tab, dealCat, doc, ver])
  useEffect(() => { if (gid && tab === 'new') api.kgChanges(gid, changeDoc).then(setChanges).catch(() => setChanges(null)) }, [gid, tab, changeDoc, ver])

  const mutate = async () => { await refreshList(); setVer((v) => v + 1) }
  const upload = async (files) => {
    const id = gid || newName.trim()
    if (!id || !files.length) return
    const r = await run(() => api.kgUpload(id, files))
    if (!r) return
    setGid(id); setNewName(''); setChangeDoc('')
    setMsg(r.results.map((x) => `${x.doc}: ${x.triples} facts, ${x.new_edges} new relations, ${x.new_entities} new entities${x.replaced ? ' (replaced)' : ''}`).concat(r.skipped.map((s) => `${s.doc}: skipped — ${s.reason}`)).join('\n'))
    await mutate(); setTab('new')
  }
  const importKb = async () => {
    const id = gid || newName.trim() || 'knowledge-base'
    const r = await run(() => api.kgFromKb({ graph_id: id, reset: false }))
    if (r) { setGid(id); setNewName(''); setMsg(`Imported the RAG knowledge base: ${r.build.triples} facts, ${r.stats.nodes} entities.`); await mutate() }
  }
  const removeDoc = async (d) => { await run(() => api.kgRemoveDoc(gid, d)); if (doc === d) setDoc(''); await mutate() }
  const deleteWs = async () => { if (window.confirm(`Delete workspace "${gid}"?`)) { await run(() => api.kgDelete(gid)); setGid(''); setData(null); const l = await refreshList(); if (l.length) setGid(l[0].graph_id) } }

  const openEntity = async (name) => {
    const p = await run(() => api.kgEntity(gid, name))
    if (p) { setProfile(p); setTab('entity') }
  }
  const search = async (e) => { e.preventDefault(); if (query.trim()) setHits((await run(() => api.kgSearch(gid, query))) || []) }
  const expand = async (entity, depth = 1) => {
    const g = await run(() => api.kgNeighbors(gid, entity, depth))
    if (g) { setData(g); setTab('graph'); setSel(g.nodes.find((n) => n.id === g.focus) || null); setTimeout(() => fg.current?.zoomToFit(400, 40), 500) }
  }
  const findPath = async () => { const r = await run(() => api.kgPath(gid, pathQ.a, pathQ.b)); if (r) { setPath(r); setData(r.graph); setTab('graph') } }
  const ask = async (q) => { const text = q ?? question; if (text.trim().length < 3) return; setQuestion(text); setAsked(await run(() => api.kgAsk(gid, text))) }

  const onPath = useMemo(() => {
    if (!path?.path?.length) return { nodes: new Set(), edges: new Set() }
    return { nodes: new Set(path.path), edges: new Set(path.path.slice(1).flatMap((n, i) => [`${path.path[i]}|${n}`, `${n}|${path.path[i]}`])) }
  }, [path])
  const graph = useMemo(() => data && ({ nodes: data.nodes.map((n) => ({ ...n })), links: data.edges.map((e) => ({ ...e })) }), [data])
  const selEdges = sel && data ? data.edges.filter((e) => sid(e.source) === sel.id || sid(e.target) === sel.id) : []
  const toggle = (arr, set, v) => set(arr.includes(v) ? arr.filter((x) => x !== v) : [...arr, v])
  const stats = graphs.find((g) => g.graph_id === gid)
  const entityBtn = (n) => <span key={n} className="chip cite" onClick={() => openEntity(n)}>{n}</span>

  return (
    <Page title="Knowledge Graph" sub="Upload press releases, filings, news and reports. NEXUS extracts who acquired, invested in, partnered with, competes with, supplies or leads whom, and merges every document into one workspace where each fact keeps its source sentence.">
      <div className="split" style={{ gridTemplateColumns: '330px minmax(0,1fr)' }}>
        <div className="stack">
          <Card title="Workspace" right={stats && <span className="small num">{stats.nodes} entities · {stats.edges} relations</span>}>
            {graphs.length > 0 && (
              <Field label="Open"><select value={gid} onChange={(e) => { setGid(e.target.value); setSel(null); setDoc(''); setCats([]) }}>
                {!gid && <option value="">—</option>}
                {graphs.map((g) => <option key={g.graph_id} value={g.graph_id}>{g.graph_id} ({g.documents} docs)</option>)}
              </select></Field>
            )}
            <Field label={graphs.length ? 'Or create a new workspace' : 'Workspace name'}>
              <input type="text" value={newName} placeholder="e.g. fintech-deals" onChange={(e) => { setNewName(e.target.value); if (e.target.value) setGid('') }} />
            </Field>
            <input ref={file} type="file" multiple hidden accept=".pdf,.txt,.md" onChange={(e) => { upload([...e.target.files]); e.target.value = '' }} />
            <div className="row">
              <Button busy={op.busy} disabled={!gid && !newName.trim()} onClick={() => file.current.click()}><Upload size={15} />Add documents</Button>
              <Button className="alt" disabled={op.busy} onClick={importKb}>From RAG</Button>
            </div>
            <p className="small muted" style={{ marginTop: 8 }}>PDF, TXT or MD. Re-adding a file replaces its earlier contribution.</p>
            {msg && <pre className="small muted" style={{ whiteSpace: 'pre-wrap', marginTop: 8, fontFamily: 'inherit' }}>{msg}</pre>}
            <Err error={op.error} />
          </Card>

          {facets && (
            <Card title="Documents">
              {facets.documents.length === 0 ? <span className="small muted">None</span> : facets.documents.map((d) => (
                <div className="kv" key={d.doc_id}>
                  <span className={`chip btn-chip ${doc === d.doc_id ? 'on' : ''}`} title="Filter to this document" onClick={() => setDoc(doc === d.doc_id ? '' : d.doc_id)}>{d.doc_id}</span>
                  <span className="small num">{d.relations} rel <button className="btn alt sm" title="Remove" onClick={() => removeDoc(d.doc_id)}><X size={12} /></button></span>
                </div>))}
            </Card>
          )}

          {facets && (
            <Card title="Filters">
              <div className="small muted" style={{ marginBottom: 4 }}>Relation</div>
              {Object.keys(CAT).filter((k) => facets.categories[k]).map((k) => (
                <span key={k} className={`chip btn-chip ${cats.includes(k) ? 'on' : ''}`} onClick={() => toggle(cats, setCats, k)}>{CAT[k].label} {facets.categories[k]}</span>))}
              <div className="small muted" style={{ margin: '10px 0 4px' }}>Entities</div>
              {Object.keys(GROUPS).map((g) => {
                const n = GROUPS[g].reduce((a, t) => a + (facets.types[t] || 0), 0)
                return n ? <span key={g} className={`chip btn-chip ${groups.includes(g) ? 'on' : ''}`} onClick={() => toggle(groups, setGroups, g)}>{g} {n}</span> : null
              })}
              <label className="check" style={{ marginTop: 10 }}><input type="checkbox" checked={repeated} onChange={(e) => setRepeated(e.target.checked)} />Only facts seen more than once</label>
              <div className="divider" />
              <div className="row">
                <a className="btn alt sm" href={api.kgExportUrl(gid, 'csv')}><Download size={13} />CSV</a>
                <a className="btn alt sm" href={api.kgExportUrl(gid, 'graphml')}><Download size={13} />GraphML</a>
                <button className="btn alt sm" onClick={deleteWs}>Delete workspace</button>
              </div>
            </Card>
          )}
        </div>

        <div>
          {!gid || !data ? <Empty>Create a workspace and add a few documents (news, press releases, filings) to build the graph.</Empty> : (<>
            <div className="tabs">
              {[['graph', 'Graph'], ['deals', 'Deals'], ['entity', 'Company profile'], ['ask', 'Ask'], ['new', "What's new"]].map(([k, l]) => (
                <button key={k} className={tab === k ? 'on' : ''} onClick={() => setTab(k)}>{l}</button>))}
            </div>

            {tab === 'graph' && (
              <div className="stack">
                <div className="graph-box" ref={box}>
                  {data.nodes.length === 0 ? <div style={{ padding: 40 }}><Empty>No facts match these filters.</Empty></div> : (
                    <ForceGraph2D
                      ref={fg} width={width} height={520} graphData={graph} backgroundColor="#fffaf0"
                      nodeId="id" cooldownTicks={120} onEngineStop={() => fg.current?.zoomToFit(400, 40)}
                      linkColor={(l) => (onPath.edges.has(`${sid(l.source)}|${sid(l.target)}`) ? C.ink : (CAT[l.category] || CAT.OTHER).color)}
                      linkWidth={(l) => (onPath.edges.has(`${sid(l.source)}|${sid(l.target)}`) ? 4 : 1.2 + Math.min(l.support, 4) * 0.6)}
                      linkLineDash={(l) => (l.negated ? [4, 3] : null)}
                      linkDirectionalArrowLength={5} linkDirectionalArrowRelPos={1}
                      linkLabel={(l) => `${sid(l.source)} —${l.relation}→ ${sid(l.target)}${fmtDeal(l) ? ` (${fmtDeal(l)})` : ''}\n${l.evidence?.[0]?.sentence || ''}`}
                      nodeLabel={(n) => `${n.label} (${n.type})`}
                      onNodeClick={(n) => setSel(n)} onNodeDblClick={(n) => openEntity(n.id)}
                      nodeCanvasObject={(n, ctx, scale) => {
                        const r = 4 + Math.min(Math.sqrt(n.mentions || 1) * 2.2, 12)
                        const hot = onPath.nodes.has(n.id) || sel?.id === n.id
                        ctx.beginPath()
                        if (n.type === 'PERSON') ctx.rect(n.x - r, n.y - r, r * 2, r * 2); else ctx.arc(n.x, n.y, r, 0, 2 * Math.PI)
                        ctx.fillStyle = PALETTE[(n.community >= 0 ? n.community : 0) % PALETTE.length]; ctx.fill()
                        ctx.lineWidth = hot ? 3 : 1; ctx.strokeStyle = hot ? C.ink : '#fffaf0'; ctx.stroke()
                        if (scale > 0.8 || hot || n.importance > 0.06) {
                          ctx.font = `700 ${Math.max(11 / scale, 3.5)}px Work Sans, sans-serif`; ctx.fillStyle = C.ink; ctx.textAlign = 'center'
                          ctx.fillText(n.label, n.x, n.y + r + 9 / scale)
                        }
                      }}
                    />
                  )}
                </div>
                <div className="legend">{Object.entries(CAT).filter(([k]) => facets?.categories[k]).map(([k, v]) => <span key={k}><i style={{ background: v.color }} />{v.label}</span>)}</div>
                <div className="small muted">Edge colour = relation type · thickness = repeated support · squares are people · click a node for evidence · double-click to open its profile.</div>

                <Card title="Find a connection">
                  <div className="row" style={{ flexWrap: 'nowrap' }}>
                    <input type="text" placeholder="from (e.g. Nvidia)" value={pathQ.a} onChange={(e) => setPathQ({ ...pathQ, a: e.target.value })} />
                    <input type="text" placeholder="to (e.g. Google)" value={pathQ.b} onChange={(e) => setPathQ({ ...pathQ, b: e.target.value })} />
                    <Button className="alt" disabled={!pathQ.a || !pathQ.b} onClick={findPath}>Trace</Button>
                  </div>
                  {path && <div style={{ marginTop: 10 }} className="small">
                    {path.hops == null ? 'No connection between these entities.' : path.steps.map((s, i) => (
                      <div key={i} className="quote"><b>{s.from}</b> —{s.relation}{s.direction === 'reverse' ? ' (reverse)' : ''}→ <b>{s.to}</b><div className="muted">{s.evidence} <span className="num">· {s.doc}</span></div></div>))}
                  </div>}
                </Card>

                {sel && (
                  <Card title={sel.label} right={<span className="row"><Tag>{sel.type}</Tag><span className="small num">{sel.mentions} mentions</span></span>}>
                    <div className="row" style={{ marginBottom: 8 }}>
                      <Button className="sm" onClick={() => openEntity(sel.id)}>Open profile</Button>
                      <Button className="alt sm" onClick={() => expand(sel.id, 1)}>Neighbours</Button>
                      <Button className="alt sm" onClick={() => expand(sel.id, 2)}>2 hops</Button>
                    </div>
                    <div className="scroll">{selEdges.map((e, i) => <Fact key={i} f={{ from: sid(e.source), to: sid(e.target), relation: e.relation, negated: e.negated, category: e.category, year: e.year, amount: e.amount, support: e.support, evidence: e.evidence }} />)}</div>
                  </Card>
                )}
              </div>
            )}

            {tab === 'deals' && (
              <Card title="Deal feed" right={
                <select value={dealCat} onChange={(e) => setDealCat(e.target.value)} style={{ width: 'auto' }}>
                  <option value="">Acquisitions, investments, partnerships</option>
                  {Object.keys(CAT).map((k) => <option key={k} value={k}>{CAT[k].label} only</option>)}
                </select>}>
                {deals.length === 0 ? <Empty>No facts of this type yet.</Empty> : (
                  <table>
                    <thead><tr><th>Year</th><th>Type</th><th>Parties</th><th>Amount</th><th className="num">Seen</th><th>Source</th></tr></thead>
                    <tbody>{deals.map((d, i) => (
                      <tr key={i}>
                        <td className="num">{d.year || '—'}</td>
                        <td><Tag tone="mute">{CAT[d.category]?.label}</Tag></td>
                        <td><b className="link" style={{ cursor: 'pointer' }} onClick={() => openEntity(d.from_id)}>{d.from}</b> {d.negated ? 'did NOT ' : ''}{d.relation} <b style={{ cursor: 'pointer' }} onClick={() => openEntity(d.to_id)}>{d.to}</b>
                          <div className="small muted">“{d.sentence}”</div></td>
                        <td className="num">{d.amount || '—'}</td>
                        <td className="num">{d.support}</td>
                        <td className="small">{d.docs.join(', ')}</td>
                      </tr>))}</tbody>
                  </table>
                )}
              </Card>
            )}

            {tab === 'entity' && (
              <div className="stack">
                <Card>
                  <form onSubmit={search} className="row" style={{ flexWrap: 'nowrap' }}>
                    <input type="text" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search a company, person or product" />
                    <Button className="alt">Search</Button>
                  </form>
                  <div style={{ marginTop: 8 }}>{hits.map((h) => <span key={h.id} className="chip cite" onClick={() => openEntity(h.id)}>{h.label}</span>)}</div>
                </Card>
                {!profile ? <Empty>Search for an entity, or double-click a node in the graph.</Empty> : (<>
                  <Card title={profile.entity.label} right={<span className="row"><Tag>{profile.entity.type}</Tag><span className="small num">{profile.entity.mentions} mentions · {profile.documents.length} docs</span></span>}>
                    {profile.entity.aliases.length > 1 && <p className="small muted">Also seen as: {profile.entity.aliases.join(', ')}</p>}
                    <div className="row" style={{ margin: '6px 0 12px' }}>
                      {Object.entries(profile.by_category).map(([k, n]) => <Tag key={k}>{CAT[k]?.label} {n}</Tag>)}
                      <Button className="alt sm" onClick={() => expand(profile.entity.id, 1)}>Show in graph</Button>
                    </div>
                    <div className="grid g2">
                      {SUMMARY.filter(([k]) => profile.summary[k].length).map(([k, l]) => (
                        <div key={k}><div className="small muted">{l}</div>{profile.summary[k].map(entityBtn)}</div>))}
                    </div>
                  </Card>
                  <Card title="All facts" right={<span className="small muted">{profile.relations.length}</span>}>
                    <div className="scroll">{profile.relations.map((r, i) => <Fact key={i} f={r} />)}</div>
                  </Card>
                </>)}
              </div>
            )}

            {tab === 'ask' && (
              <div className="stack">
                <Card>
                  <form onSubmit={(e) => { e.preventDefault(); ask() }} className="row" style={{ flexWrap: 'nowrap' }}>
                    <input type="text" value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Who did Microsoft acquire?" />
                    <Button busy={op.busy} disabled={question.trim().length < 3}>Ask</Button>
                  </form>
                  <div style={{ marginTop: 8 }}>{EXAMPLES.map((q) => <span key={q} className="chip cite" onClick={() => ask(q)}>{q}</span>)}</div>
                </Card>
                {asked && (
                  <Card title="Answer" right={asked.grounded ? <Tag tone="good" fill>From graph facts</Tag> : <Tag tone="warn" fill>Not in the graph</Tag>}>
                    <div className="answer" style={{ whiteSpace: 'pre-wrap' }}>{asked.answer}</div>
                    {asked.facts.map((f, i) => <div key={i} className="quote small"><b>[{i + 1}]</b> “{f.sentence}” <span className="num muted">· {f.doc}</span></div>)}
                    {asked.passages.length > 0 && <>
                      <div className="divider" />
                      <div className="small muted" style={{ marginBottom: 6 }}>Related passages from the RAG knowledge base</div>
                      {asked.passages.map((p, i) => <div key={i} className="quote small"><b>{p.source}</b> — {p.text.slice(0, 280)}{p.text.length > 280 ? '…' : ''}</div>)}
                    </>}
                  </Card>
                )}
              </div>
            )}

            {tab === 'new' && (
              <div className="stack">
                <Card title="What the latest upload added" right={
                  <select value={changeDoc} onChange={(e) => setChangeDoc(e.target.value)} style={{ width: 'auto' }}>
                    <option value="">Most recent document</option>
                    {facets?.documents.map((d) => <option key={d.doc_id} value={d.doc_id}>{d.doc_id}</option>)}
                  </select>}>
                  {!changes?.doc ? <Empty>No documents yet.</Empty> : (<>
                    <p className="small muted" style={{ marginBottom: 8 }}><b>{changes.doc}</b> — {changes.new_relations.length} new relations, {changes.new_entities.length} new entities, {changes.reinforced} existing relations confirmed again.</p>
                    {changes.new_entities.length > 0 && <div style={{ marginBottom: 10 }}>{changes.new_entities.map((e) => entityBtn(e.label))}</div>}
                    <div className="scroll">{changes.new_relations.map((f, i) => <Fact key={i} f={f} />)}</div>
                  </>)}
                </Card>
              </div>
            )}
          </>)}
        </div>
      </div>
    </Page>
  )
}

function Fact({ f }) {
  const cat = CAT[f.category] || CAT.OTHER
  const ev = f.evidence?.length ? f.evidence : (f.sentence ? [{ sentence: f.sentence, doc: f.doc }] : [])
  return (
    <div className="quote" style={{ borderLeftColor: cat.color }}>
      <b>{f.from}</b> —{f.negated ? 'NOT ' : ''}{f.relation}→ <b>{f.to}</b>{' '}
      <Tag>{cat.label}</Tag> {fmtDeal(f) && <span className="num small">{fmtDeal(f)}</span>} {f.support > 1 && <span className="num small">×{f.support}</span>}
      {ev.slice(0, 2).map((e, k) => <div key={k} className="small muted">“{e.sentence}” <span className="num">· {e.doc}</span></div>)}
    </div>
  )
}
