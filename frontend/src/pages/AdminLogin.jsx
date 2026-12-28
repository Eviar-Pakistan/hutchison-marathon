import { useState } from 'react'
import { adminLogin } from '../api.js'

export default function AdminLogin({
  onSuccess,
  title = 'Admin login',
  subtitle = 'Use the admin ID and password. The same login works on multiple devices.',
  storagePrefix = 'hpw_admin',
}) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setSubmitting(true)
    try {
      const data = await adminLogin(username.trim(), password)
      localStorage.setItem(`${storagePrefix}_access`, data.access)
      localStorage.setItem(`${storagePrefix}_refresh`, data.refresh)
      localStorage.setItem(`${storagePrefix}_username`, data.username)
      onSuccess()
    } catch (err) {
      setError(err.message || 'Login failed.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="admin-page admin-login-page">
      <main className="form-layout">
        <section className="panel form-panel">
          <img
            className="form-center-top"
            src="/center_top.png"
            alt="Hutchison Ports Walkathon 2027 Pakistan"
          />
          <h2>{title}</h2>
          <p className="muted">{subtitle}</p>
          <form onSubmit={handleSubmit}>
            <label>
              Username
              <span className="glass-input-shell">
                <input
                  value={username}
                  onChange={(event) => setUsername(event.target.value)}
                  autoComplete="username"
                />
              </span>
            </label>
            <label>
              Password
              <span className="glass-input-shell glass-input-shell--password">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  className="password-toggle"
                  onClick={() => setShowPassword((value) => !value)}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  title={showPassword ? 'Hide password' : 'Show password'}
                >
                  {showPassword ? (
                    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none">
                      <path
                        d="M3 3l18 18M9.88 9.88A3 3 0 0014.12 14.12M7.5 7.6C5.2 9 3.7 11 3 12c1.2 2.8 4.9 7 9 7 1.5 0 2.9-.4 4.2-1M10.1 5.2A10.3 10.3 0 0112 5c4.1 0 7.8 4.2 9 7-.4 1-1.2 2.3-2.4 3.6"
                        stroke="currentColor"
                        strokeWidth="2"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      />
                    </svg>
                  ) : (
                    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none">
                      <path
                        d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"
                        stroke="currentColor"
                        strokeWidth="2"
                        strokeLinejoin="round"
                      />
                      <circle
                        cx="12"
                        cy="12"
                        r="3"
                        stroke="currentColor"
                        strokeWidth="2"
                      />
                    </svg>
                  )}
                </button>
              </span>
            </label>
            {error ? <p className="error banner">{error}</p> : null}
            <button type="submit" disabled={submitting}>
              {submitting ? 'Signing in...' : 'Login'}
            </button>
          </form>
        </section>
      </main>
    </div>
  )
}
