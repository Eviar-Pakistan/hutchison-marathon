import { useState } from 'react'
import { adminLogin } from '../api.js'

export default function AdminLogin({ onSuccess }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setSubmitting(true)
    try {
      const data = await adminLogin(username.trim(), password)
      localStorage.setItem('hpw_admin_access', data.access)
      localStorage.setItem('hpw_admin_refresh', data.refresh)
      localStorage.setItem('hpw_admin_username', data.username)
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
          <h2>Admin login</h2>
          <p className="muted">
            Use the admin ID and password. The same login works on multiple devices.
          </p>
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
              <span className="glass-input-shell">
                <input
                  type="password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  autoComplete="current-password"
                />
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
