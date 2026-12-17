// Sign in with Google (Google Identity Services, popup). Needs the server's googleClientId.
let client = null
let pending = null

function loadScript() {
  return new Promise((ok, fail) => {
    if (window.google?.accounts?.oauth2) return ok()
    const s = document.createElement('script')
    s.src = 'https://accounts.google.com/gsi/client'
    s.async = true
    s.onload = ok
    s.onerror = () => fail(new Error('Could not load Google sign-in. Check your connection.'))
    document.head.appendChild(s)
  })
}

/** Load Google's script ahead of time, so the popup can open straight from the click. */
export async function prepareGoogle(clientId) {
  if (client || !clientId) return
  await loadScript()
  client = window.google.accounts.oauth2.initTokenClient({
    client_id: clientId,
    scope: 'openid email profile',
    prompt: 'select_account',
    callback: (resp) => {
      const p = pending; pending = null
      if (!p) return
      if (resp?.access_token) p.ok(resp.access_token)
      else p.fail(resp?.error === 'access_denied' ? null : new Error('Google sign-in did not finish. Please try again.'))
    },
    error_callback: () => { const p = pending; pending = null; p?.fail(null) },   // popup closed
  })
}

/** Opens Google's account chooser. Resolves with an access token; rejects with null if the person closed it. */
export function askGoogle() {
  if (!client) return Promise.reject(new Error('Google sign-in is still loading. Try again in a second.'))
  return new Promise((ok, fail) => { pending = { ok, fail }; client.requestAccessToken() })
}
