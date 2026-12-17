import { createContext, useCallback, useContext, useRef, useState } from 'react'
import { PLATFORMS } from './api.js'

const ToastCtx = createContext(() => {})
export const useToast = () => useContext(ToastCtx)

export function ToastProvider({ children }) {
  const [items, setItems] = useState([])
  const n = useRef(0)
  const push = useCallback((text, tone = 'ok') => {
    const id = ++n.current
    setItems((xs) => [...xs, { id, text, tone }])
    setTimeout(() => setItems((xs) => xs.filter((x) => x.id !== id)), 4200)
  }, [])
  return (
    <ToastCtx.Provider value={push}>
      {children}
      <div className="toasts" role="status" aria-live="polite">
        {items.map((t) => <div key={t.id} className={`toast ${t.tone}`}>{t.text}</div>)}
      </div>
    </ToastCtx.Provider>
  )
}

export function Logo({ size = 34 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true">
      <rect width="32" height="32" rx="9" fill="#2A2357" />
      <path d="M26 13l5-3-1 5z" fill="#FF4365" />
      <rect x="4" y="12" width="24" height="7" rx="3.5" fill="#FF4365" />
      <circle cx="12" cy="15.5" r="2" fill="#fff" />
      <circle cx="20" cy="15.5" r="2" fill="#fff" />
    </svg>
  )
}

const STEPS = [['queued', 'Queued'], ['running', 'AI writing'], ['done', 'Done']]

/** Shows where a background job is: queued in Redis, running on a worker, done. */
export function JobPill({ job }) {
  if (!job) return null
  const failed = job.status === 'failed'
  const at = failed ? -1 : STEPS.findIndex(([s]) => s === job.status)
  return (
    <div className={`jobpill ${failed ? 'failed' : ''}`} aria-live="polite">
      {failed ? <span className="step bad">Stopped</span> : STEPS.map(([s, label], i) => (
        <span key={s} className={`step ${i < at || job.status === 'done' ? 'past' : ''} ${i === at && job.status !== 'done' ? 'now' : ''}`}>
          <i aria-hidden="true" />{label}
        </span>
      ))}
      {job.error && !failed && <span className="retry">{job.error}</span>}
    </div>
  )
}

export function Field({ label, hint, children }) {
  return (
    <label className="field">
      <span className="lbl">{label}</span>
      {children}
      {hint && <span className="hint">{hint}</span>}
    </label>
  )
}

export function PlatformChips({ value, onChange, single = false }) {
  const toggle = (p) => {
    if (single) return onChange(p)
    onChange(value.includes(p) ? value.filter((x) => x !== p) : [...value, p])
  }
  return (
    <div className="chips" role="group" aria-label="Platforms">
      {Object.keys(PLATFORMS).map((p) => {
        const on = single ? value === p : value.includes(p)
        return (
          <button type="button" key={p} className={`chip ${on ? 'on' : ''}`} aria-pressed={on} onClick={() => toggle(p)}>
            {p}
          </button>
        )
      })}
    </div>
  )
}

export function BrandSelect({ brands, value, onChange, allowNone = true }) {
  return (
    <select value={value || ''} onChange={(e) => onChange(e.target.value || null)}>
      {allowNone && <option value="">No brand</option>}
      {!allowNone && !brands.length && <option value="">Add a brand first</option>}
      {brands.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
    </select>
  )
}

export function ScoreRing({ score }) {
  const r = 30, c = 2 * Math.PI * r
  const tone = score >= 75 ? 'var(--jade)' : score >= 50 ? 'var(--yellow)' : 'var(--red)'
  return (
    <svg className="ring" viewBox="0 0 76 76" role="img" aria-label={`Score ${score} out of 100`}>
      <circle cx="38" cy="38" r={r} className="ring-bg" />
      <circle cx="38" cy="38" r={r} className="ring-fg" stroke={tone}
        strokeDasharray={c} strokeDashoffset={c * (1 - score / 100)} transform="rotate(-90 38 38)" />
      <text x="38" y="44" textAnchor="middle">{score}</text>
    </svg>
  )
}

export const StatusBadge = ({ status }) => <span className={`badge s-${status}`}>{status === 'ready' ? 'Ready to post' : status}</span>

export function Empty({ title, children, action }) {
  return (
    <div className="empty">
      <Logo size={44} />
      <h3>{title}</h3>
      <p>{children}</p>
      {action}
    </div>
  )
}
