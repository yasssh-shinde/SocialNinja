const BASE = (import.meta.env.VITE_API_URL || '') + '/api'
const KEY = 'sn_token'

export const session = {
  get: () => localStorage.getItem(KEY),
  set: (t) => localStorage.setItem(KEY, t),
  clear: () => localStorage.removeItem(KEY),
}

export async function api(path, { method = 'GET', body } = {}) {
  const token = session.get()
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`
  let res
  try {
    res = await fetch(BASE + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) })
  } catch {
    throw new Error('Cannot reach SocialNinja. Check your connection and try again.')
  }
  let data = null
  try { data = await res.json() } catch { /* empty body */ }
  if (res.status === 401 && token) {
    session.clear()
    window.dispatchEvent(new Event('sn:logout'))
  }
  if (!res.ok) throw new Error(data?.error || `Request failed (${res.status})`)
  return data
}

const wait = (ms) => new Promise((r) => setTimeout(r, ms))

/** Start a background AI job and poll until a Celery worker finishes it. */
export async function runJob(kind, input, onUpdate) {
  let job = await api(`/ai/${kind}`, { method: 'POST', body: input })
  onUpdate?.(job)
  let delay = 600
  const started = Date.now()
  while (job.status === 'queued' || job.status === 'running') {
    if (Date.now() - started > 180000) throw new Error('This is taking longer than usual. Check Recent AI work on the dashboard in a minute.')
    await wait(delay)
    delay = Math.min(delay * 1.4, 3000)
    job = await api(`/jobs/${job.id}`)
    onUpdate?.(job)
  }
  if (job.status === 'failed') throw new Error(job.error || 'The AI could not finish this. Please try again.')
  return job.result
}

// Server facts, loaded once at start: where the website lives (/ locally, /website/ on the Vercel deploy).
export const server = { siteUrl: '/', storage: 'database' }
export async function loadServerConfig() {
  try { Object.assign(server, await api('/config')) } catch { /* keep defaults */ }
}

export const PLATFORMS = { Instagram: 2200, Facebook: 63206, LinkedIn: 3000, X: 280, Threads: 500, TikTok: 2200 }

export function toLocalInput(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

export function fmtWhen(iso) {
  if (!iso) return 'Not scheduled'
  return new Date(iso).toLocaleString(undefined, { weekday: 'short', day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' })
}
