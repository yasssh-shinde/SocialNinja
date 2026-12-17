import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { Field, useToast } from '../ui.jsx'

export default function Settings({ user, setUser }) {
  const toast = useToast()
  const [info, setInfo] = useState(null)
  const [name, setName] = useState(user.name || '')
  const [key, setKey] = useState('')
  const [busy, setBusy] = useState(false)

  const load = () => api('/settings').then(setInfo).catch((e) => toast(e.message, 'bad'))
  useEffect(() => { load() }, []) // eslint-disable-line react-hooks/exhaustive-deps

  async function save(body, msg) {
    setBusy(true)
    try {
      setUser(await api('/settings', { method: 'PUT', body }))
      await load()
      toast(msg)
      setKey('')
    } catch (e) { toast(e.message, 'bad') } finally { setBusy(false) }
  }

  return (
    <div className="page">
      <header className="head"><div><p className="eyebrow">Settings</p><h1>Your account</h1></div></header>
      <div className="create">
        <form className="card" onSubmit={(e) => { e.preventDefault(); save({ geminiKey: key.trim() }, 'AI switched on') }}>
          <h2><span className="spark" aria-hidden="true">✦</span> AI writer (Google Gemini)</h2>
          {info?.geminiKey ? (
            <p className="ok-line">✓ Switched on with your key {info.geminiKey}</p>
          ) : info?.serverKey ? (
            <p className="ok-line">✓ Switched on for everyone on this server. You can add your own key too.</p>
          ) : (
            <p className="muted">AI is off. It takes about a minute and it's free:</p>
          )}
          <ol className="steps-list">
            <li>Open <a className="link" href="https://aistudio.google.com/apikey" target="_blank" rel="noreferrer">Google AI Studio</a> and sign in with Google.</li>
            <li>Click <b>Create API key</b> and copy it.</li>
            <li>Paste it below and save.</li>
          </ol>
          <Field label="Gemini API key" hint="Kept in your SocialNinja account only and used just for your AI requests.">
            <div className="keyrow">
              <input type="password" value={key} onChange={(e) => setKey(e.target.value)} placeholder={info?.geminiKey ? 'Paste a new key to replace it' : 'AIza…'} autoComplete="off" />
              <button className="btn main" disabled={busy || key.trim().length < 20}>Save</button>
            </div>
          </Field>
          {info?.geminiKey && (
            <button type="button" className="btn danger sm" disabled={busy} onClick={() => save({ geminiKey: '' }, 'Key removed')}>Remove my key</button>
          )}
        </form>

        <form className="card" onSubmit={(e) => { e.preventDefault(); save({ name }, 'Saved') }}>
          <h2>Profile</h2>
          <Field label="Name"><input value={name} onChange={(e) => setName(e.target.value)} maxLength={100} /></Field>
          <Field label="Email" hint={user.google ? 'Signed in with Google' : null}><input value={user.email} disabled /></Field>
          <div className="actions"><button className="btn ghost" disabled={busy}>Save profile</button></div>
        </form>
      </div>
    </div>
  )
}
