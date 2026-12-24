import { useState } from 'react'
import { giveWelcomePack, lookupCode, proceedAsIs } from '../api.js'

export default function AdminDashboard({ onLogout }) {
  const [code, setCode] = useState('')
  const [participant, setParticipant] = useState(null)
  const [error, setError] = useState('')
  const [status, setStatus] = useState('')
  const [loading, setLoading] = useState(false)
  const [acting, setActing] = useState(false)

  function logout() {
    localStorage.removeItem('hpw_admin_access')
    localStorage.removeItem('hpw_admin_refresh')
    localStorage.removeItem('hpw_admin_username')
    onLogout()
  }

  function authToken() {
    return localStorage.getItem('hpw_admin_access')
  }

  async function handleLookup(event) {
    event.preventDefault()
    setError('')
    setStatus('')
    setParticipant(null)
    setLoading(true)
    try {
      const data = await lookupCode(code.trim(), authToken())
      setParticipant(data)
    } catch (err) {
      if (err.status === 401) {
        logout()
        return
      }
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function runAction(action) {
    if (!participant) return
    setActing(true)
    setError('')
    setStatus('')
    try {
      const data = action === 'welcome'
        ? await giveWelcomePack(participant.id, authToken())
        : await proceedAsIs(participant.id, authToken())
      setParticipant(data)
      setStatus(
        action === 'welcome'
          ? 'Welcome pack given and participant marked as checked in.'
          : 'Participant marked as checked in.',
      )
    } catch (err) {
      if (err.status === 401) {
        logout()
        return
      }
      if (err.data?.registration) setParticipant(err.data.registration)
      setError(err.message)
    } finally {
      setActing(false)
    }
  }

  const alreadyCheckedIn = participant?.participate === 1

  return (
    <div className="admin-page">
      <div className="page">
        <header className="topbar">
          <div>
            <p className="eyebrow">HutchisonPort Walkathon 2026</p>
            <h1>Check-in Desk</h1>
          </div>
          <button type="button" className="secondary" onClick={logout}>Logout</button>
        </header>

        <main className="layout">
          <section className="panel">
            <h2>Search unique code</h2>
            <form className="search-row" onSubmit={handleLookup}>
              <input
                value={code}
                onChange={(event) => setCode(event.target.value.replace(/\D/g, '').slice(0, 5))}
                placeholder="12345"
                maxLength={5}
                inputMode="numeric"
              />
              <button type="submit" disabled={loading}>
                {loading ? 'Searching...' : 'Search'}
              </button>
            </form>
            {error ? <p className="error banner">{error}</p> : null}
            {status ? <p className="success banner">{status}</p> : null}
          </section>

          {participant ? (
            <section className="panel">
              <h2>Participant details</h2>
              <dl className="details">
                <div><dt>Name</dt><dd>{participant.full_name}</dd></div>
                <div><dt>Contact No</dt><dd>{participant.contact_number}</dd></div>
                <div><dt>Email Address</dt><dd>{participant.email}</dd></div>
                <div><dt>CNIC Number</dt><dd>{participant.cnic}</dd></div>
                <div><dt>Unique Code</dt><dd>{participant.unique_code}</dd></div>
                <div><dt>Welcome Pack</dt><dd>{participant.welcome_pack === 1 ? 'Given' : 'Not given'}</dd></div>
                <div><dt>Participate</dt><dd>{participant.participate === 1 ? 'Checked in' : 'Not checked in'}</dd></div>
              </dl>

              <div className="actions">
                <button
                  type="button"
                  onClick={() => runAction('welcome')}
                  disabled={acting || alreadyCheckedIn}
                >
                  Give Welcome Pack
                </button>
                <button
                  type="button"
                  className="secondary"
                  onClick={() => runAction('proceed')}
                  disabled={acting || alreadyCheckedIn}
                >
                  Proceed as it is
                </button>
              </div>
            </section>
          ) : null}
        </main>
      </div>
    </div>
  )
}
