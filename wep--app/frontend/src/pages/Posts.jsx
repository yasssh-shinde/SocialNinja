import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { Empty, StatusBadge, useToast } from '../ui.jsx'

const FILTERS = [['', 'All'], ['draft', 'Drafts'], ['scheduled', 'Scheduled'], ['ready', 'Ready to post'], ['published', 'Published']]

function dayKey(iso) {
  if (!iso) return 'Not scheduled'
  return new Date(iso).toLocaleDateString(undefined, { weekday: 'long', day: 'numeric', month: 'long' })
}

export default function Posts({ go, edit, brands }) {
  const toast = useToast()
  const [posts, setPosts] = useState(null)
  const [filter, setFilter] = useState('')

  const load = () => api('/posts').then(setPosts).catch((e) => toast(e.message, 'bad'))
  useEffect(() => { load() }, []) // eslint-disable-line react-hooks/exhaustive-deps

  async function update(p, body, msg) {
    try {
      const next = await api(`/posts/${p.id}`, { method: 'PUT', body })
      setPosts((xs) => xs.map((x) => (x.id === p.id ? next : x)))
      toast(msg)
    } catch (e) { toast(e.message, 'bad') }
  }

  async function remove(p) {
    if (!window.confirm('Delete this post? This cannot be undone.')) return
    try {
      await api(`/posts/${p.id}`, { method: 'DELETE' })
      setPosts((xs) => xs.filter((x) => x.id !== p.id))
      toast('Post deleted')
    } catch (e) { toast(e.message, 'bad') }
  }

  const shown = (posts || []).filter((p) => !filter || p.status === filter)
  const groups = shown.reduce((m, p) => { const k = dayKey(p.scheduledAt); (m[k] ||= []).push(p); return m }, {})
  const brandName = (id) => brands.find((b) => b.id === id)?.name

  return (
    <div className="page">
      <header className="head">
        <div><p className="eyebrow">Content calendar</p><h1>Your posts</h1></div>
        <button className="btn main" onClick={() => go('create')}>Create a post</button>
      </header>
      <div className="filters" role="tablist" aria-label="Filter by status">
        {FILTERS.map(([v, label]) => (
          <button key={v} role="tab" aria-selected={filter === v} className={filter === v ? 'on' : ''} onClick={() => setFilter(v)}>
            {label} <small>{(posts || []).filter((p) => !v || p.status === v).length}</small>
          </button>
        ))}
      </div>

      {posts === null ? <p className="muted">Loading…</p> : !shown.length ? (
        <Empty title={filter ? 'No posts here' : 'No posts yet'} action={<button className="btn ghost" onClick={() => go('planner')}>Plan posts with AI</button>}>
          Write one yourself or let the AI planner draft a few weeks for you.
        </Empty>
      ) : Object.entries(groups).map(([day, items]) => (
        <section key={day} className="day">
          <h2>{day}</h2>
          {items.map((p) => (
            <article key={p.id} className="post">
              <div className="post-top">
                <time>{p.scheduledAt ? new Date(p.scheduledAt).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' }) : '—'}</time>
                <StatusBadge status={p.status} />
                {p.platforms.map((x) => <span key={x} className="plat">{x}</span>)}
                {brandName(p.brandId) && <span className="muted sm">{brandName(p.brandId)}</span>}
                {p.score != null && <span className="pts">Score {p.score}</span>}
              </div>
              <p className="post-text">{p.text}</p>
              {p.imageIdea && <p className="idea">Photo idea: {p.imageIdea}</p>}
              <div className="post-actions">
                <button className="btn ghost sm" onClick={() => edit(p)}>Edit</button>
                {p.status === 'draft' && p.scheduledAt && (
                  <button className="btn ghost sm" onClick={() => update(p, { status: 'scheduled' }, 'Scheduled')}>Schedule</button>
                )}
                {['ready', 'scheduled'].includes(p.status) && (
                  <button className="btn ghost sm" onClick={() => { navigator.clipboard?.writeText(p.text); update(p, { status: 'published' }, 'Copied and marked as published') }}>
                    Copy &amp; mark published
                  </button>
                )}
                <button className="btn danger sm" onClick={() => remove(p)}>Delete</button>
              </div>
            </article>
          ))}
        </section>
      ))}
    </div>
  )
}
