import { useState } from 'react'
import { api } from '../api.js'
import { Empty, Field, useToast } from '../ui.jsx'

const BLANK = { name: '', industry: '', audience: '', tone: 'friendly', location: '' }

export default function Brands({ brands, reloadBrands }) {
  const toast = useToast()
  const [form, setForm] = useState(BLANK)
  const [editId, setEditId] = useState(null)
  const [busy, setBusy] = useState(false)
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  async function save(e) {
    e.preventDefault()
    setBusy(true)
    try {
      await api(editId ? `/brands/${editId}` : '/brands', { method: editId ? 'PUT' : 'POST', body: form })
      toast(editId ? 'Brand updated' : 'Brand added')
      setForm(BLANK); setEditId(null)
      await reloadBrands()
    } catch (err) { toast(err.message, 'bad') } finally { setBusy(false) }
  }

  async function remove(b) {
    if (!window.confirm(`Delete ${b.name}? Its posts stay, without a brand.`)) return
    try { await api(`/brands/${b.id}`, { method: 'DELETE' }); toast('Brand deleted'); reloadBrands() } catch (err) { toast(err.message, 'bad') }
  }

  return (
    <div className="page">
      <header className="head"><div><p className="eyebrow">Brands</p><h1>Teach the AI how you sound.</h1></div></header>
      <div className="create">
        <form className="card" onSubmit={save}>
          <h2>{editId ? 'Edit brand' : 'Add a brand'}</h2>
          <Field label="Name"><input required value={form.name} onChange={set('name')} maxLength={120} /></Field>
          <Field label="What you do" hint="Example: home bakery selling custom cakes"><input value={form.industry} onChange={set('industry')} /></Field>
          <Field label="Who you sell to" hint="Example: young families in Pune"><input value={form.audience} onChange={set('audience')} /></Field>
          <div className="two">
            <Field label="Tone of voice"><input value={form.tone} onChange={set('tone')} /></Field>
            <Field label="City or area"><input value={form.location} onChange={set('location')} /></Field>
          </div>
          <div className="actions">
            {editId && <button type="button" className="btn ghost" onClick={() => { setEditId(null); setForm(BLANK) }}>Cancel</button>}
            <button className="btn main" disabled={busy}>{editId ? 'Save changes' : 'Add brand'}</button>
          </div>
        </form>
        <section>
          {brands.length ? (
            <div className="brands">
              {brands.map((b) => (
                <article key={b.id} className="card brand-card">
                  <h3>{b.name}</h3>
                  <dl>
                    {b.industry && <><dt>Does</dt><dd>{b.industry}</dd></>}
                    {b.audience && <><dt>For</dt><dd>{b.audience}</dd></>}
                    {b.tone && <><dt>Sounds</dt><dd>{b.tone}</dd></>}
                    {b.location && <><dt>Where</dt><dd>{b.location}</dd></>}
                  </dl>
                  <div className="post-actions">
                    <button className="btn ghost sm" onClick={() => { setEditId(b.id); setForm({ ...BLANK, ...b }) }}>Edit</button>
                    <button className="btn danger sm" onClick={() => remove(b)}>Delete</button>
                  </div>
                </article>
              ))}
            </div>
          ) : <Empty title="No brands yet">Add your business so every caption sounds like you.</Empty>}
        </section>
      </div>
    </div>
  )
}
