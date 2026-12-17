import { useState } from 'react'
import { fmtWhen, runJob } from '../api.js'
import { BrandSelect, Field, JobPill, PlatformChips, useToast } from '../ui.jsx'

const tomorrow = () => { const d = new Date(Date.now() + 864e5); return d.toISOString().slice(0, 10) }

export default function Planner({ brands, go }) {
  const toast = useToast()
  const [form, setForm] = useState({ brandId: brands[0]?.id || '', platforms: ['Instagram'], weeks: 2, perWeek: 3, startDate: tomorrow(), goal: '' })
  const [job, setJob] = useState(null)
  const [created, setCreated] = useState([])
  const set = (k) => (v) => setForm((f) => ({ ...f, [k]: v?.target ? v.target.value : v }))
  const busy = ['queued', 'running'].includes(job?.status)

  async function plan(e) {
    e.preventDefault()
    setCreated([])
    try {
      const r = await runJob('plan', { ...form, brandId: form.brandId || brands[0]?.id, tzOffset: new Date().getTimezoneOffset() }, setJob)
      setCreated(r.created)
      toast(`${r.created.length} draft posts added to your calendar`)
    } catch (err) {
      setJob((j) => ({ ...(j || {}), status: 'failed', error: err.message }))
      toast(err.message, 'bad')
    }
  }

  if (!brands.length) {
    return (
      <div className="page">
        <header className="head"><div><p className="eyebrow">AI planner</p><h1>Plan weeks of posts in one go.</h1></div></header>
        <div className="nudge"><p>The planner writes in your brand's voice, so add a brand first.</p><button className="btn main" onClick={() => go('brands')}>Add a brand</button></div>
      </div>
    )
  }

  const total = form.weeks * form.perWeek
  return (
    <div className="page">
      <header className="head"><div><p className="eyebrow">AI planner</p><h1>Plan weeks of posts in one go.</h1></div></header>
      <div className="create">
        <form className="card" onSubmit={plan}>
          <Field label="Brand"><BrandSelect brands={brands} value={form.brandId} onChange={set('brandId')} allowNone={false} /></Field>
          <Field label="Platforms"><PlatformChips value={form.platforms} onChange={set('platforms')} /></Field>
          <div className="two">
            <Field label="How many weeks">
              <select value={form.weeks} onChange={(e) => set('weeks')(+e.target.value)}>{[1, 2, 3, 4].map((n) => <option key={n} value={n}>{n}</option>)}</select>
            </Field>
            <Field label="Posts a week">
              <select value={form.perWeek} onChange={(e) => set('perWeek')(+e.target.value)}>{[1, 2, 3, 4, 5, 6, 7].map((n) => <option key={n} value={n}>{n}</option>)}</select>
            </Field>
          </div>
          <Field label="Start on"><input type="date" value={form.startDate} onChange={set('startDate')} required /></Field>
          <Field label="Goal (optional)" hint="Example: more weekday lunch orders, launch of our new menu">
            <input value={form.goal} onChange={set('goal')} maxLength={300} />
          </Field>
          <button className="btn main wide" disabled={busy || !form.platforms.length}>{busy ? 'Planning…' : `Plan ${total} posts`}</button>
          <JobPill job={job} />
          {busy && <p className="muted sm">Big plans take up to a minute. You can leave this page; the drafts will still appear in Posts.</p>}
        </form>

        <section className="card">
          <h2>Your new drafts</h2>
          {created.length ? (
            <>
              <ul className="plan">
                {created.map((p) => (
                  <li key={p.id}>
                    <span className="when">{fmtWhen(p.scheduledAt)}</span>
                    <p>{p.text}</p>
                    {p.imageIdea && <small>Photo idea: {p.imageIdea}</small>}
                  </li>
                ))}
              </ul>
              <button className="btn main" onClick={() => go('posts')}>Review and schedule</button>
            </>
          ) : (
            <p className="muted">Drafts appear here. Nothing is posted or scheduled until you approve it.</p>
          )}
        </section>
      </div>
    </div>
  )
}
