import { useState } from 'react'
import { giveWelcomePack, listRegistrations, lookupCode, proceedAsIs } from '../api.js'

function formatCnic(value) {
  const digits = (value || '').replace(/\D/g, '')
  if (digits.length !== 13) return value || ''
  return `${digits.slice(0, 5)}-${digits.slice(5, 12)}-${digits.slice(12)}`
}

export default function AdminDashboard({ onLogout }) {
  const [code, setCode] = useState('')
  const [participant, setParticipant] = useState(null)
  const [allParticipants, setAllParticipants] = useState(null)
  const [error, setError] = useState('')
  const [status, setStatus] = useState('')
  const [loading, setLoading] = useState(false)
  const [listing, setListing] = useState(false)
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
    setAllParticipants(null)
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

  async function handleShowAll() {
    setError('')
    setStatus('')
    setParticipant(null)
    setListing(true)
    try {
      const data = await listRegistrations(authToken())
      setAllParticipants(data)
      setStatus(data.length ? `Showing ${data.length} registrations.` : 'No registrations found.')
    } catch (err) {
      if (err.status === 401) {
        logout()
        return
      }
      setAllParticipants(null)
      setError(err.message)
    } finally {
      setListing(false)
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
    <div className="admin-page admin-desk-page">
      <div className="page admin-desk">
        <header className="topbar admin-desk-topbar">
          <img
            className="admin-desk-logo"
            src="/center_top.png"
            alt="Hutchison Ports Walkathon 2027 Pakistan"
          />
          <div className="admin-desk-heading">
            <p className="eyebrow">HutchisonPort Walkathon 2027</p>
            <h1>Check-in Desk</h1>
          </div>
          <button type="button" className="secondary" onClick={logout}>Logout</button>
        </header>

        <main className="layout admin-desk-layout">
          <section className="panel admin-glass-panel">
            <h2>Search unique code</h2>
            <form className="search-row" onSubmit={handleLookup}>
              <span className="glass-input-shell search-input-shell">
                <input
                  value={code}
                  onChange={(event) => setCode(event.target.value.replace(/\D/g, '').slice(0, 5))}
                  placeholder="12345"
                  maxLength={5}
                  inputMode="numeric"
                />
              </span>
              <button type="submit" disabled={loading}>
                {loading ? 'Searching...' : 'Search'}
              </button>
              <button
                type="button"
                className="secondary"
                onClick={handleShowAll}
                disabled={listing}
              >
                {listing ? 'Loading...' : 'Show all data'}
              </button>
            </form>
            {error ? <p className="error banner">{error}</p> : null}
            {status ? <p className="success banner">{status}</p> : null}
          </section>

          {participant ? (
            <section className="panel admin-glass-panel">
              <h2>Participant details</h2>
              <dl className="details">
                <div><dt>Name</dt><dd>{participant.full_name}</dd></div>
                <div><dt>Contact No</dt><dd>{participant.contact_number}</dd></div>
                <div><dt>Email Address</dt><dd>{participant.email}</dd></div>
                <div><dt>CNIC Number</dt><dd>{formatCnic(participant.cnic)}</dd></div>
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

          {allParticipants ? (
            <section className="panel admin-glass-panel">
              <h2>All registrations</h2>
              <div className="data-table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Name</th>
                      <th>Contact</th>
                      <th>Email</th>
                      <th>CNIC</th>
                      <th>Code</th>
                      <th>Welcome Pack</th>
                      <th>Participate</th>
                    </tr>
                  </thead>
                  <tbody>
                    {allParticipants.length ? allParticipants.map((row) => (
                      <tr key={row.id}>
                        <td>{row.full_name}</td>
                        <td>{row.contact_number}</td>
                        <td>{row.email}</td>
                        <td>{formatCnic(row.cnic)}</td>
                        <td>{row.unique_code}</td>
                        <td>{row.welcome_pack === 1 ? 'Given' : 'Not given'}</td>
                        <td>{row.participate === 1 ? 'Checked in' : 'Not checked in'}</td>
                      </tr>
                    )) : (
                      <tr>
                        <td colSpan={7}>No registrations yet.</td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </section>
          ) : null}
        </main>
      </div>
    </div>
  )
}
