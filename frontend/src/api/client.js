// Thin fetch wrapper. All routes live under /api (proxied to FastAPI by Vite).
async function call(path, { method = 'GET', body, form } = {}) {
  const res = await fetch(`/api${path}`, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : undefined,
    body: form ?? (body ? JSON.stringify(body) : undefined),
  })
  let data = null
  try { data = await res.json() } catch { /* empty body */ }
  if (!res.ok) {
    const d = data?.detail
    const msg = Array.isArray(d) ? d.map((e) => `${e.loc?.slice(1).join('.')}: ${e.msg}`).join('; ') : d
    throw new Error(msg || `Request failed (${res.status})`)
  }
  return data
}

const qs = (o) => new URLSearchParams(o).toString()

export const api = {
  health: () => call('/health'),

  // Knowledge RAG
  ragQuery: (b) => call('/rag/query', { method: 'POST', body: b }),
  ragIngest: (b) => call('/rag/ingest', { method: 'POST', body: b }),
  ragIngestFile: (file) => { const f = new FormData(); f.append('file', file); return call('/rag/ingest/file', { method: 'POST', form: f }) },
  ragStats: () => call('/rag/stats'),
  ragMemory: (id = 'ui') => call(`/rag/memory?session_id=${encodeURIComponent(id)}`),
  ragReset: () => call('/rag/memory', { method: 'DELETE' }),
  ragLog: (limit = 30) => call(`/rag/log?limit=${limit}`),
  ragLogClear: () => call('/rag/log', { method: 'DELETE' }),
  ragDelete: (name) => call(`/rag/source/${encodeURIComponent(name)}`, { method: 'DELETE' }),

  // Agents
  compliance: (b) => call('/compliance-check', { method: 'POST', body: b }),
  complianceFile: (file, regulations) => { const f = new FormData(); f.append('file', file); f.append('regulations', regulations.join(',')); return call('/compliance-check/file', { method: 'POST', form: f }) },
  complianceRuns: () => call('/compliance/runs'),
  complianceRun: (id) => call(`/compliance/runs/${encodeURIComponent(id)}`),
  complianceDelete: (id) => call(`/compliance/runs/${encodeURIComponent(id)}`, { method: 'DELETE' }),
  diligence: (file, query) => { const f = new FormData(); f.append('file', file); f.append('query', query); return call('/diligence/analyze', { method: 'POST', form: f }) },
  diligenceRuns: () => call('/diligence/runs'),
  diligenceRun: (id) => call(`/diligence/runs/${encodeURIComponent(id)}`),
  diligenceDelete: (id) => call(`/diligence/runs/${encodeURIComponent(id)}`, { method: 'DELETE' }),

  // Knowledge graph
  kgList: () => call('/kg'),
  kgBuild: (b) => call('/kg/build', { method: 'POST', body: b }),
  kgFromKb: (b) => call('/kg/build-from-kb', { method: 'POST', body: b }),
  kgGet: (id, f = {}) => call(`/kg/${encodeURIComponent(id)}?${qs(Object.fromEntries(Object.entries(f).filter(([, v]) => v !== '' && v != null)))}`),
  kgFacets: (id) => call(`/kg/${encodeURIComponent(id)}/facets`),
  kgUpload: (id, files) => { const f = new FormData(); files.forEach((x) => f.append('files', x)); return call(`/kg/${encodeURIComponent(id)}/documents`, { method: 'POST', form: f }) },
  kgRemoveDoc: (id, doc) => call(`/kg/${encodeURIComponent(id)}/documents/${encodeURIComponent(doc)}`, { method: 'DELETE' }),
  kgEntity: (id, name) => call(`/kg/${encodeURIComponent(id)}/entity?${qs({ name })}`),
  kgDeals: (id, category = '', doc = '') => call(`/kg/${encodeURIComponent(id)}/deals?${qs({ category, doc })}`),
  kgChanges: (id, doc = '') => call(`/kg/${encodeURIComponent(id)}/changes?${qs({ doc })}`),
  kgAsk: (id, question) => call(`/kg/${encodeURIComponent(id)}/ask`, { method: 'POST', body: { question } }),
  kgExportUrl: (id, format) => `/api/kg/${encodeURIComponent(id)}/export?format=${format}`,
  kgSearch: (id, q) => call(`/kg/${encodeURIComponent(id)}/search?${qs({ q })}`),
  kgNeighbors: (id, entity, depth = 1) => call(`/kg/${encodeURIComponent(id)}/neighbors?${qs({ entity, depth })}`),
  kgPath: (id, source, target) => call(`/kg/${encodeURIComponent(id)}/path?${qs({ source, target })}`),
  kgDelete: (id) => call(`/kg/${encodeURIComponent(id)}`, { method: 'DELETE' }),

  // Evals
  evals: () => call('/evals'),
  evalsRun: (suites, limit) => call('/evals/run', { method: 'POST', body: { suites, limit } }),
  evalsStatus: () => call('/evals/status'),
}
