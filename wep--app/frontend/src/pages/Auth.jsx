import { useEffect, useState } from 'react'
import { api, server, session } from '../api.js'
import { Field, Logo } from '../ui.jsx'
import { askGoogle, prepareGoogle } from '../google.js'

export default function Auth({ onIn }) {
  const [mode, setMode] = useState('login')
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })
  const googleOn = Boolean(server.googleClientId)
  useEffect(() => { if (googleOn) prepareGoogle(server.googleClientId).catch((e) => setError(e.message)) }, [googleOn])

  async function google() {
    setError('')
    try {
      const accessToken = await askGoogle()
      setBusy(true)
      const out = await api('/auth/google', { method: 'POST', body: { accessToken } })
      session.set(out.token)
      onIn(out.user, out.isNew)
    } catch (err) {
      if (err) setError(err.message)   // null = the person closed Google's window
    } finally {
      setBusy(false)
    }
  }

  async function submit(e) {
    e.preventDefault()
    setBusy(true); setError('')
    try {
      const out = await api(`/auth/${mode}`, { method: 'POST', body: form })
      session.set(out.token)
      onIn(out.user)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const signup = mode === 'signup'
  return (
    <div className="auth">
      <section className="auth-pitch">
        <a className="brand" href={server.siteUrl}><Logo /><span>Social<b>Ninja</b></span></a>
        <h1>Write a week of posts before your chai gets cold.</h1>
        <p>Gemini writes the captions, scores them and plans your month. You pick, tweak and schedule.</p>
        <ul>
          <li>3 caption options in your brand's voice</li>
          <li>A score and fixes before you post</li>
          <li>A full content calendar in one click</li>
        </ul>
      </section>
      <form className="auth-card" onSubmit={submit}>
        <h2>{signup ? 'Create your account' : 'Log in'}</h2>
        {googleOn && (
          <>
            <button type="button" className="btn gbtn wide" onClick={google} disabled={busy}>
              <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M22 12.2c0-.7-.1-1.4-.2-2H12v3.9h5.6a4.8 4.8 0 01-2.1 3.1v2.6h3.4c2-1.8 3.1-4.5 3.1-7.6z" fill="#4285F4"/><path d="M12 22.5c2.8 0 5.2-.9 6.9-2.5l-3.4-2.6c-.9.6-2.1 1-3.5 1-2.7 0-5-1.8-5.8-4.3H2.7v2.7A10.5 10.5 0 0012 22.5z" fill="#34A853"/><path d="M6.2 14.1a6.3 6.3 0 010-4.1V7.3H2.7a10.5 10.5 0 000 9.5z" fill="#FBBC05"/><path d="M12 5.6c1.5 0 2.9.5 4 1.6l3-3A10.5 10.5 0 002.7 7.3L6.2 10C7 7.4 9.3 5.6 12 5.6z" fill="#EA4335"/></svg>
              Continue with Google
            </button>
            <p className="or-line"><span>or with email</span></p>
          </>
        )}
        {signup && <Field label="Your name"><input value={form.name} onChange={set('name')} autoComplete="name" /></Field>}
        <Field label="Email"><input type="email" required value={form.email} onChange={set('email')} autoComplete="email" /></Field>
        <Field label="Password" hint={signup ? 'At least 8 characters' : null}>
          <input type="password" required minLength={signup ? 8 : undefined} value={form.password} onChange={set('password')}
            autoComplete={signup ? 'new-password' : 'current-password'} />
        </Field>
        {error && <p className="err" role="alert">{error}</p>}
        <button className="btn main wide" disabled={busy}>{busy ? 'One moment…' : signup ? 'Create account' : 'Log in'}</button>
        <p className="switch">
          {signup ? 'Already have an account?' : 'New to SocialNinja?'}{' '}
          <button type="button" className="link" onClick={() => { setMode(signup ? 'login' : 'signup'); setError('') }}>
            {signup ? 'Log in' : 'Create an account'}
          </button>
        </p>
        <p className="switch"><a className="link" href={server.siteUrl}>← Back to the website</a></p>
      </form>
    </div>
  )
}
