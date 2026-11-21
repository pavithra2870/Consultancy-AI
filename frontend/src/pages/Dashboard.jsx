import { useEffect, useState } from 'react'
import { api } from '../api/client.js'
import { Page, Card, Stat, Empty, pct } from '../ui.jsx'

// Headline number per eval suite, pulled live from the stored results.
const HEADLINES = {
  rag_squad: ['hybrid_rerank_recall@5', 'Recall@5 (SQuAD v2)', pct],
  rag_gdpr: ['hybrid_rerank_article_hit@5', 'Article hit@5 (GDPR)', pct],
  rag_abstention: ['best_balanced_accuracy', 'Abstention balanced acc.', pct],
  compliance: ['unseen_f1', 'Compliance F1 (unseen policies)', (x) => x?.toFixed(2)],
  kg: ['triple_f1_strict', 'Triple extraction F1', (x) => x?.toFixed(2)],
  diligence: ['amount_and_category_f1', 'Financial extraction F1', (x) => x?.toFixed(2)],
  rag_generation: ['faithfulness', 'Answer faithfulness', pct],
}

const MODULES = [
  ['rag', 'Knowledge RAG', 'Hybrid BM25 + dense retrieval, RRF fusion, cross-encoder rerank. Every claim is cited; out-of-corpus questions are refused.'],
  ['graph', 'Knowledge Graph', 'Subject–predicate–object triples with evidence, alias merging, path finding and search across documents.'],
  ['compliance', 'Compliance', 'Does a privacy policy state what GDPR Article 13 and the CCPA require? Every answer is a quote, checked in the policy.'],
  ['diligence', 'Due Diligence', 'PDF → financial figures, ranked risks and a deterministic verdict.'],
]

export default function Dashboard({ go, health }) {
  const [suites, setSuites] = useState([])
  useEffect(() => { api.evals().then((r) => setSuites(r.suites)).catch(() => {}) }, [])

  return (
    <Page title="NEXUS" sub="Document intelligence that runs on your machine by default. Every module is measured.">
      <Card title="Measured quality" right={<button className="btn alt sm" onClick={() => go('evals')}>All evaluations →</button>}>
        {suites.length === 0 ? <Empty>No evaluations run yet. Open Evaluations and run the suites.</Empty> : (
          <div className="grid g4">
            {suites.filter((s) => HEADLINES[s.suite]).map((s) => {
              const [key, label, fmt] = HEADLINES[s.suite]
              return <Stat key={s.suite} value={fmt(s.metrics[key]) ?? '—'} label={label} />
            })}
          </div>
        )}
      </Card>

      <div className="grid g3" style={{ marginTop: 16 }}>
        {MODULES.map(([id, name, blurb]) => (
          <button key={id} className="card" style={{ textAlign: 'left', cursor: 'pointer', font: 'inherit', color: 'inherit' }} onClick={() => go(id)}>
            <h3 style={{ marginBottom: 6 }}>{name}</h3>
            <div className="small muted">{blurb}</div>
          </button>
        ))}
      </div>

      {health?.ollama?.status !== 'online' && (
        <div className="err" style={{ marginTop: 16 }}>Ollama is offline. Retrieval and graphs still work; generated answers and summaries need <code>ollama serve</code>.</div>
      )}
    </Page>
  )
}
