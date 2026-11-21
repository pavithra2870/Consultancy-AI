import { useEffect, useState } from 'react'
import { BookOpen, ShieldCheck, FileSearch, Network, FlaskConical, LayoutDashboard } from 'lucide-react'
import { api } from './api/client.js'
import Dashboard from './pages/Dashboard.jsx'
import Rag from './pages/Rag.jsx'
import Compliance from './pages/Compliance.jsx'
import Diligence from './pages/Diligence.jsx'
import Graph from './pages/Graph.jsx'
import Evals from './pages/Evals.jsx'

const NAV = [
  { id: 'dashboard', label: 'Overview', icon: LayoutDashboard, page: Dashboard },
  { group: 'Knowledge' },
  { id: 'rag', label: 'Knowledge RAG', icon: BookOpen, page: Rag },
  { id: 'graph', label: 'Knowledge Graph', icon: Network, page: Graph },
  { group: 'Analysis' },
  { id: 'compliance', label: 'Compliance', icon: ShieldCheck, page: Compliance },
  { id: 'diligence', label: 'Due Diligence', icon: FileSearch, page: Diligence },
  { group: 'Quality' },
  { id: 'evals', label: 'Evaluations', icon: FlaskConical, page: Evals },
]

export default function App() {
  const [view, setView] = useState(() => window.location.hash.slice(1) || 'dashboard')
  const [health, setHealth] = useState(null)

  useEffect(() => { window.location.hash = view }, [view])
  useEffect(() => { api.health().then(setHealth).catch(() => setHealth({ status: 'offline' })) }, [])

  const active = NAV.find((n) => n.id === view) || NAV[0]
  const Page = active.page
  const llm = health?.ollama

  return (
    <div className="shell">
      <aside className="side">
        <div className="brand">
          <svg className="logo" viewBox="0 0 40 40" aria-hidden="true">
            <rect width="40" height="40" rx="9" fill="#c4931f" />
            <path d="M11 29V11L29 29V11" fill="none" stroke="#2a1f14" strokeWidth="3.6" strokeLinecap="round" strokeLinejoin="round" />
            <g fill="#f4ecdc" stroke="#2a1f14" strokeWidth="2">
              <circle cx="11" cy="11" r="3.6" /><circle cx="11" cy="29" r="3.6" /><circle cx="29" cy="29" r="3.6" /><circle cx="29" cy="11" r="3.6" />
            </g>
          </svg>
          NEXUS
        </div>
        <div className="brand-sub">Local-first document intelligence</div>
        {NAV.map((n, i) => n.group
          ? <div className="nav-label" key={i}>{n.group}</div>
          : <button key={n.id} className={`nav ${n.id === active.id ? 'on' : ''}`} onClick={() => setView(n.id)}><n.icon size={17} strokeWidth={2.4} />{n.label}</button>)}
        <div className="side-foot">
          <div><span className={`dot ${health?.status === 'online' ? 'ok' : ''}`} />API {health?.status === 'online' ? 'online' : 'offline'}</div>
          <div><span className={`dot ${llm?.status === 'online' ? 'ok' : ''}`} />{llm?.status === 'online' ? llm.current_model : 'Ollama offline'}</div>
        </div>
      </aside>
      <main className="main"><Page go={setView} health={health} /></main>
    </div>
  )
}
