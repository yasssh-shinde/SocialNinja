import { useEffect, useState } from 'react'
import { api, PLATFORMS, runJob, toLocalInput } from '../api.js'
import { BrandSelect, Field, JobPill, PlatformChips, ScoreRing, useToast } from '../ui.jsx'

const TONES = ['Brand default', 'Friendly', 'Professional', 'Funny', 'Bold', 'Inspiring']

export default function Create({ post, brands, go }) {
  const toast = useToast()
  const [brandId, setBrandId] = useState(post?.brandId || brands[0]?.id || null)
  const [text, setText] = useState(post?.text || '')
  const [platforms, setPlatforms] = useState(post?.platforms?.length ? post.platforms : ['Instagram'])
  const [when, setWhen] = useState(toLocalInput(post?.scheduledAt))
  const [score, setScore] = useState(post?.score != null ? { score: post.score } : null)
  const [saving, setSaving] = useState(false)
  // brands can arrive after this page opens: pick the first one once they do
  useEffect(() => { if (!post && !brandId && brands.length) setBrandId(brands[0].id) }, [brands]) // eslint-disable-line react-hooks/exhaustive-deps

  const [topic, setTopic] = useState('')
  const [tone, setTone] = useState(TONES[0])
  const [aiFor, setAiFor] = useState(platforms[0] || 'Instagram')
  const [captions, setCaptions] = useState([])
  const [tags, setTags] = useState([])
  const [jobs, setJobs] = useState({})
  const track = (k) => (job) => setJobs((j) => ({ ...j, [k]: job }))
  const busy = (k) => ['queued', 'running'].includes(jobs[k]?.status)

  async function ai(kind, input, done) {
    try {
      done(await runJob(kind, { ...input, brandId }, track(kind)))
    } catch (e) {
      setJobs((j) => ({ ...j, [kind]: { ...(j[kind] || {}), status: 'failed', error: e.message } }))
      toast(e.message, 'bad')
    }
  }

  const write = (e) => {
    e.preventDefault()
    setCaptions([])
    ai('captions', { topic, platform: aiFor, tone: tone === TONES[0] ? '' : tone }, (r) => setCaptions(r.captions))
  }

  const over = platforms.filter((p) => [...text].length > PLATFORMS[p])

  async function save(status) {
    if (status === 'scheduled' && !when) return toast('Pick a date and time first', 'bad')
    setSaving(true)
    const body = { text, platforms, brandId, status, scheduledAt: when ? new Date(when).toISOString() : null, score: score?.score ?? null }
    try {
      await api(post ? `/posts/${post.id}` : '/posts', { method: post ? 'PUT' : 'POST', body })
      toast(status === 'scheduled' ? 'Scheduled' : 'Saved as draft')
      go('posts')
    } catch (e) {
      toast(e.message, 'bad')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="page">
      <header className="head">
        <div>
          <p className="eyebrow">{post ? 'Edit post' : 'New post'}</p>
          <h1>{post ? 'Polish it, then schedule.' : 'What do you want to say?'}</h1>
        </div>
      </header>

      <div className="create">
        <form className="card ai-card" onSubmit={write}>
          <h2><span className="spark" aria-hidden="true">✦</span> Write with AI</h2>
          <Field label="Brand"><BrandSelect brands={brands} value={brandId} onChange={setBrandId} /></Field>
          <Field label="Topic or idea" hint="Example: 20% off all cakes this weekend for Diwali">
            <textarea rows={3} required value={topic} onChange={(e) => setTopic(e.target.value)} maxLength={500} />
          </Field>
          <div className="two">
            <Field label="Write for">
              <select value={aiFor} onChange={(e) => setAiFor(e.target.value)}>
                {Object.keys(PLATFORMS).map((p) => <option key={p}>{p}</option>)}
              </select>
            </Field>
            <Field label="Tone">
              <select value={tone} onChange={(e) => setTone(e.target.value)}>{TONES.map((t) => <option key={t}>{t}</option>)}</select>
            </Field>
          </div>
          <button className="btn main wide" disabled={busy('captions') || !topic.trim()}>
            {busy('captions') ? 'Writing…' : 'Write 3 captions'}
          </button>
          <JobPill job={jobs.captions} />
          {captions.length > 0 && (
            <ol className="captions">
              {captions.map((c, i) => (
                <li key={i}>
                  <p>{c}</p>
                  <button type="button" className="btn ghost sm" onClick={() => { setText(c); setScore(null); toast('Caption added to your post') }}>Use this</button>
                </li>
              ))}
            </ol>
          )}
        </form>

        <section className="card editor">
          <h2>Your post</h2>
          <Field label="Post on"><PlatformChips value={platforms} onChange={setPlatforms} /></Field>
          <Field label="Caption">
            <textarea rows={9} value={text} onChange={(e) => { setText(e.target.value); setScore(null) }} placeholder="Write here, or pick an AI caption." />
          </Field>
          <div className="meters">
            {platforms.map((p) => {
              const n = [...text].length, max = PLATFORMS[p]
              return (
                <span key={p} className={n > max ? 'over' : ''}>
                  {p} <b>{n.toLocaleString()}</b>/{max.toLocaleString()}
                </span>
              )
            })}
          </div>
          {over.length > 0 && <p className="err">Too long for {over.join(', ')}. Shorten it or untick {over.length > 1 ? 'those platforms' : 'that platform'}.</p>}

          <div className="tools">
            <button type="button" className="btn ghost" disabled={!text.trim() || busy('hashtags')}
              onClick={() => ai('hashtags', { text, platform: platforms[0] }, (r) => setTags(r.hashtags.filter((t) => !text.toLowerCase().includes(t.toLowerCase()))))}>
              {busy('hashtags') ? 'Finding hashtags…' : '# Suggest hashtags'}
            </button>
            <button type="button" className="btn ghost" disabled={!text.trim() || busy('score')}
              onClick={() => ai('score', { text, platform: platforms[0] }, setScore)}>
              {busy('score') ? 'Scoring…' : 'Score this post'}
            </button>
          </div>
          <JobPill job={busy('hashtags') || jobs.hashtags?.status === 'failed' ? jobs.hashtags : busy('score') || jobs.score?.status === 'failed' ? jobs.score : null} />

          {tags.length > 0 && (
            <div className="tags" aria-label="Suggested hashtags">
              {tags.map((t) => (
                <button key={t} type="button" className="tag" onClick={() => { setText((x) => `${x.trimEnd()} ${t}`); setTags(tags.filter((y) => y !== t)) }}>
                  + {t}
                </button>
              ))}
            </div>
          )}

          {score && (
            <div className="score">
              <ScoreRing score={score.score} />
              <div>
                {score.verdict && <p className="verdict">{score.verdict}</p>}
                {score.working?.length > 0 && <><h3>Working</h3><ul>{score.working.map((x, i) => <li key={i}>{x}</li>)}</ul></>}
                {score.improve?.length > 0 && <><h3>Make it better</h3><ul>{score.improve.map((x, i) => <li key={i}>{x}</li>)}</ul></>}
                {score.bestTime && <p className="muted">Best time: {score.bestTime}</p>}
              </div>
            </div>
          )}

          <div className="schedule">
            <Field label="Date and time"><input type="datetime-local" value={when} onChange={(e) => setWhen(e.target.value)} /></Field>
            <div className="actions">
              <button className="btn ghost" disabled={saving || !text.trim() || over.length > 0} onClick={() => save('draft')}>Save draft</button>
              <button className="btn main" disabled={saving || !text.trim() || over.length > 0 || !platforms.length} onClick={() => save('scheduled')}>Schedule</button>
            </div>
          </div>
        </section>
      </div>
    </div>
  )
}
