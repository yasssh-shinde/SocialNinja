import { useEffect, useState } from 'react'
import { api, fmtWhen } from '../api.js'
import { Empty, StatusBadge } from '../ui.jsx'

const KIND = { captions: 'Captions', hashtags: 'Hashtags', score: 'Post score', plan: 'Content plan' }

export default function Dashboard({ user, go, edit, brands }) {
  const [stats, setStats] = useState(null)
  const [posts, setPosts] = useState([])
  const [jobs, setJobs] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([api('/stats'), api('/posts'), api('/jobs')])
      .then(([s, p, j]) => { setStats(s); setPosts(p); setJobs(j) })
      .catch((e) => setError(e.message))
  }, [])

  const now = Date.now()
  const upcoming = posts.filter((p) => p.scheduledAt && p.status !== 'published' && Date.parse(p.scheduledAt) >= now - 864e5).slice(0, 6)
  const hour = new Date().getHours()
  const hello = hour < 12 ? 'Good morning' : hour < 17 ? 'Good afternoon' : 'Good evening'

  return (
    <div className="page">
      <header className="head">
        <div>
          <p className="eyebrow">{new Date().toLocaleDateString(undefined, { weekday: 'long', day: 'numeric', month: 'long' })}</p>
          <h1>{hello}, {user.name?.split(' ')[0] || 'ninja'}.</h1>
        </div>
        <button className="btn main" onClick={() => go('create')}>Create a post</button>
      </header>
      {error && <p className="err" role="alert">{error}</p>}

      {stats && (
        <section className="tiles" aria-label="Your numbers">
          <Tile n={stats.nextSevenDays} label="Planned for the next 7 days" />
          <Tile n={stats.ready} label="Ready to post now" tone={stats.ready ? 'hot' : ''} />
          <Tile n={stats.published} label="Published" />
          <Tile n={stats.avgScore ?? '–'} label="Average AI score" />
        </section>
      )}

      {!user.aiReady && (
        <div className="nudge ai">
          <p><b>Switch on the AI writer.</b> Paste a free Gemini key once and every AI button starts working.</p>
          <button className="btn main" onClick={() => go('settings')}>Add Gemini key</button>
        </div>
      )}

      {!brands.length && (
        <div className="nudge">
          <p><b>Tell SocialNinja about your business.</b> Captions and plans sound like you once a brand is set up.</p>
          <button className="btn ghost" onClick={() => go('brands')}>Add a brand</button>
        </div>
      )}

      <div className="cols">
        <section className="card">
          <h2>Coming up</h2>
          {upcoming.length ? (
            <ul className="list">
              {upcoming.map((p) => (
                <li key={p.id}>
                  <button className="row" onClick={() => edit(p)}>
                    <span className="when">{fmtWhen(p.scheduledAt)}</span>
                    <span className="txt">{p.text}</span>
                    <StatusBadge status={p.status} />
                  </button>
                </li>
              ))}
            </ul>
          ) : (
            <Empty title="Nothing on the calendar yet" action={<button className="btn ghost" onClick={() => go('planner')}>Plan my month with AI</button>}>
              Let the AI planner fill your next few weeks, then edit what you like.
            </Empty>
          )}
        </section>
        <section className="card">
          <h2>Recent AI work</h2>
          <p className="sub">Each request runs in the background, so you can keep working.</p>
          {jobs.length ? (
            <ul className="jobs">
              {jobs.slice(0, 8).map((j) => (
                <li key={j.id}>
                  <span className={`dot ${j.status}`} aria-hidden="true" />
                  <span>{KIND[j.kind] || j.kind}</span>
                  <small>{j.status === 'failed' ? j.error : j.status}</small>
                  <time>{new Date(j.createdAt).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })}</time>
                </li>
              ))}
            </ul>
          ) : <p className="muted">No AI requests yet.</p>}
        </section>
      </div>
    </div>
  )
}

function Tile({ n, label, tone = '' }) {
  return <div className={`tile ${tone}`}><b>{n}</b><span>{label}</span></div>
}
