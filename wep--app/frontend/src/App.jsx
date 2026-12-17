import { useCallback, useEffect, useState } from 'react'
import { api, loadServerConfig, server, session } from './api.js'
import { Logo, ToastProvider } from './ui.jsx'
import Auth from './pages/Auth.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Create from './pages/Create.jsx'
import Posts from './pages/Posts.jsx'
import Planner from './pages/Planner.jsx'
import Brands from './pages/Brands.jsx'
import Settings from './pages/Settings.jsx'

const NAV = [
  ['dashboard', 'Dashboard', 'M3 12l9-8 9 8M5 10v10h5v-6h4v6h5V10'],
  ['create', 'Create post', 'M12 5v14M5 12h14'],
  ['posts', 'Posts', 'M4 6h16M4 12h16M4 18h10'],
  ['planner', 'AI planner', 'M7 3v3M17 3v3M4 8h16M5 5h14v15H5zM9 13l2 2 4-4'],
  ['brands', 'Brands', 'M4 7l8-4 8 4-8 4zM4 12l8 4 8-4M4 17l8 4 8-4'],
  ['settings', 'Settings', 'M12 15a3 3 0 100-6 3 3 0 000 6zM19.4 15a1.7 1.7 0 00.3 1.8l.1.1a2 2 0 11-2.8 2.8l-.1-.1a1.7 1.7 0 00-1.8-.3 1.7 1.7 0 00-1 1.5V21a2 2 0 11-4 0v-.1a1.7 1.7 0 00-1.1-1.5 1.7 1.7 0 00-1.8.3l-.1.1a2 2 0 11-2.8-2.8l.1-.1a1.7 1.7 0 00.3-1.8 1.7 1.7 0 00-1.5-1H3a2 2 0 110-4h.1a1.7 1.7 0 001.5-1.1 1.7 1.7 0 00-.3-1.8l-.1-.1a2 2 0 112.8-2.8l.1.1a1.7 1.7 0 001.8.3H9a1.7 1.7 0 001-1.5V3a2 2 0 114 0v.1a1.7 1.7 0 001 1.5 1.7 1.7 0 001.8-.3l.1-.1a2 2 0 112.8 2.8l-.1.1a1.7 1.7 0 00-.3 1.8V9a1.7 1.7 0 001.5 1H21a2 2 0 110 4h-.1a1.7 1.7 0 00-1.5 1z'],
]

const pageFromHash = () => {
  const p = location.hash.replace(/^#\/?/, '').split('?')[0]
  return NAV.some(([id]) => id === p) ? p : 'dashboard'
}

export default function App() {
  return <ToastProvider><Shell /></ToastProvider>
}

function Shell() {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)
  const [page, setPage] = useState(pageFromHash)
  const [brands, setBrands] = useState([])
  const [editing, setEditing] = useState(null)

  const loadBrands = useCallback(() => api('/brands').then(setBrands).catch(() => {}), [])

  useEffect(() => {
    const onHash = () => setPage(pageFromHash())
    const onLogout = () => setUser(null)
    window.addEventListener('hashchange', onHash)
    window.addEventListener('sn:logout', onLogout)
    const me = session.get() ? api('/auth/me').then(setUser).catch(() => {}) : null
    Promise.all([loadServerConfig(), me]).finally(() => setReady(true))
    return () => { window.removeEventListener('hashchange', onHash); window.removeEventListener('sn:logout', onLogout) }
  }, [])

  useEffect(() => { if (user) loadBrands() }, [user, loadBrands])

  const go = (p) => { location.hash = `/${p}` }
  const edit = (post) => { setEditing(post); go('create') }

  if (!ready) return <div className="boot"><Logo size={48} /></div>
  if (!user) return <Auth onIn={(u, isNew) => { setUser(u); go(isNew ? 'brands' : 'dashboard') }} />

  const shared = { brands, go, edit, reloadBrands: loadBrands }
  return (
    <div className="shell">
      <a className="skip" href="#main">Skip to content</a>
      <aside className="side">
        <div className="brand"><Logo /><span>Social<b>Ninja</b></span></div>
        <nav aria-label="Main">
          {NAV.map(([id, label, d]) => (
            <a key={id} href={`#/${id}`} className={page === id ? 'on' : ''} aria-current={page === id ? 'page' : undefined}
              onClick={() => id === 'create' && setEditing(null)}>
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d={d} /></svg>{label}
            </a>
          ))}
        </nav>
        <div className="me">
          {user.avatar
            ? <img className="avatar" src={user.avatar} alt="" referrerPolicy="no-referrer" />
            : <span className="avatar" aria-hidden="true">{(user.name || user.email)[0].toUpperCase()}</span>}
          <span className="who"><b>{user.name || 'You'}</b><small>{user.email}</small></span>
          <span className="me-links"><a className="link" href={server.siteUrl}>Website</a> · <button className="link" onClick={() => { session.clear(); location.href = server.siteUrl }}>Log out</button></span>
        </div>
      </aside>
      <main id="main" tabIndex={-1}>
        {server.storage === 'temporary' && (
          <p className="temp-note" role="status">
            <b>Test mode:</b> this copy has no database connected yet, so accounts and posts can disappear.
            Connect one in Vercel (Storage → Create database) to keep them.
          </p>
        )}
        {page === 'dashboard' && <Dashboard user={user} {...shared} />}
        {page === 'create' && <Create key={editing?.id || 'new'} post={editing} {...shared} />}
        {page === 'posts' && <Posts {...shared} />}
        {page === 'planner' && <Planner {...shared} />}
        {page === 'brands' && <Brands {...shared} />}
        {page === 'settings' && <Settings user={user} setUser={setUser} />}
      </main>
    </div>
  )
}
