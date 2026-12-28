import { useEffect, useRef, useState } from 'react'
import {
  certificatePreviewUrl,
  getOpsJob,
  opsSummary,
  reminderPreviewUrl,
  retryFailedOpsJob,
  startCertificateJob,
  startReminderJob,
} from '../api.js'
import AdminLogin from './AdminLogin.jsx'

const OPS_STORAGE = 'hpw_ops'

function authToken() {
  return localStorage.getItem(`${OPS_STORAGE}_access`)
}

function JobCard({ job, onRetry, retrying }) {
  if (!job) return null
  const pending = Math.max((job.total || 0) - (job.sent || 0) - (job.failed || 0), 0)
  const progress = job.total ? Math.round(((job.sent + job.failed) / job.total) * 100) : 0

  return (
    <div className="ops-job-card">
      <div className="ops-job-head">
        <strong>{job.job_type === 'reminder' ? 'Reminder' : 'Certificate'} job #{job.id}</strong>
        <span className={`ops-status ops-status-${job.status}`}>{job.status}</span>
      </div>
      <p className="muted">
        {job.sent} sent · {job.failed} failed · {pending} pending · {job.total} total
      </p>
      <div className="ops-progress-track" aria-hidden="true">
        <div className="ops-progress-fill" style={{ width: `${progress}%` }} />
      </div>
      {job.failed > 0 ? (
        <button type="button" className="secondary" disabled={retrying} onClick={() => onRetry(job.id)}>
          {retrying ? 'Retrying…' : 'Retry failed'}
        </button>
      ) : null}
    </div>
  )
}

function OpsDashboard({ onLogout }) {
  const [counts, setCounts] = useState(null)
  const [recentJobs, setRecentJobs] = useState([])
  const [activeJob, setActiveJob] = useState(null)
  const [error, setError] = useState('')
  const [status, setStatus] = useState('')
  const [loading, setLoading] = useState(true)
  const [starting, setStarting] = useState('')
  const [retrying, setRetrying] = useState(false)
  const pollRef = useRef(null)

  function logout() {
    localStorage.removeItem(`${OPS_STORAGE}_access`)
    localStorage.removeItem(`${OPS_STORAGE}_refresh`)
    localStorage.removeItem(`${OPS_STORAGE}_username`)
    onLogout()
  }

  async function refreshSummary() {
    const data = await opsSummary(authToken())
    setCounts(data.counts)
    setRecentJobs(data.recent_jobs || [])
  }

  useEffect(() => {
    let cancelled = false
    ;(async () => {
      setLoading(true)
      setError('')
      try {
        await refreshSummary()
      } catch (err) {
        if (err.status === 401) {
          logout()
          return
        }
        if (!cancelled) setError(err.message || 'Failed to load ops summary.')
      } finally {
        if (!cancelled) setLoading(false)
      }
    })()
    return () => {
      cancelled = true
    }
  }, [])

  useEffect(() => {
    if (!activeJob || activeJob.status === 'done' || activeJob.status === 'failed') {
      if (pollRef.current) {
        clearInterval(pollRef.current)
        pollRef.current = null
      }
      return undefined
    }

    pollRef.current = setInterval(async () => {
      try {
        const job = await getOpsJob(activeJob.id, authToken())
        setActiveJob(job)
        if (job.status === 'done' || job.status === 'failed') {
          await refreshSummary()
          setStatus(
            job.status === 'done'
              ? `${job.job_type} job #${job.id} finished: ${job.sent} sent.`
              : `${job.job_type} job #${job.id} finished with ${job.failed} failure(s).`,
          )
        }
      } catch (err) {
        if (err.status === 401) logout()
      }
    }, 2500)

    return () => {
      if (pollRef.current) clearInterval(pollRef.current)
    }
  }, [activeJob?.id, activeJob?.status])

  async function startReminders() {
    if (!window.confirm('Queue reminder emails for everyone who has not received one yet?')) {
      return
    }
    setStarting('reminder')
    setError('')
    setStatus('')
    try {
      const job = await startReminderJob(authToken(), 'not_sent')
      setActiveJob(job)
      setStatus(`Reminder job #${job.id} queued (${job.total} recipients). Run the outbox worker to send.`)
      await refreshSummary()
    } catch (err) {
      if (err.status === 401) {
        logout()
        return
      }
      setError(err.message)
    } finally {
      setStarting('')
    }
  }

  async function startCertificates() {
    if (
      !window.confirm(
        'Queue certificates for all checked-in participants who have not received one yet?',
      )
    ) {
      return
    }
    setStarting('certificate')
    setError('')
    setStatus('')
    try {
      const job = await startCertificateJob(authToken())
      setActiveJob(job)
      setStatus(
        `Certificate job #${job.id} queued (${job.total} recipients). Run the outbox worker to send.`,
      )
      await refreshSummary()
    } catch (err) {
      if (err.status === 401) {
        logout()
        return
      }
      setError(err.message)
    } finally {
      setStarting('')
    }
  }

  async function handleRetry(jobId) {
    setRetrying(true)
    setError('')
    try {
      const job = await retryFailedOpsJob(jobId, authToken())
      setActiveJob(job)
      setStatus(`Re-queued failed items for job #${job.id}.`)
      await refreshSummary()
    } catch (err) {
      if (err.status === 401) {
        logout()
        return
      }
      setError(err.message)
    } finally {
      setRetrying(false)
    }
  }

  async function openPreview(kind) {
    const token = authToken()
    const url = kind === 'reminder' ? reminderPreviewUrl() : certificatePreviewUrl()
    setError('')

    // Open synchronously on click so the browser does not block the popup
    // after the async PDF/HTML fetch finishes.
    const previewTab = window.open('about:blank', '_blank')
    if (!previewTab) {
      setError('Preview blocked. Allow popups for this site, then try again.')
      return
    }
    try {
      previewTab.document.write(
        '<p style="font-family:sans-serif;padding:24px">Loading preview…</p>',
      )
      previewTab.document.close()
    } catch {
      // Cross-origin/about:blank write can fail in some browsers; continue.
    }

    try {
      const res = await fetch(url, { headers: { Authorization: `Bearer ${token}` } })
      if (res.status === 401) {
        previewTab.close()
        logout()
        return
      }
      if (!res.ok) throw new Error('Preview failed.')
      const blob = await res.blob()
      const objectUrl = URL.createObjectURL(blob)
      previewTab.location.href = objectUrl
      // Keep the blob URL alive long enough for the tab to load the PDF
      window.setTimeout(() => URL.revokeObjectURL(objectUrl), 60_000)
    } catch (err) {
      try {
        previewTab.close()
      } catch {
        // ignore
      }
      setError(err.message || 'Preview failed.')
    }
  }

  return (
    <div className="admin-page ops-page">
      <div className="page ops-desk">
        <header className="topbar admin-desk-topbar">
          <img
            className="admin-desk-logo"
            src="/center_top.png"
            alt="Hutchison Ports Walkathon 2027 Pakistan"
          />
          <div className="admin-desk-heading">
            <p className="eyebrow">Hutchison Ports Walkathon 2027</p>
            <h1>Ops control</h1>
          </div>
          <button type="button" className="secondary" onClick={logout}>
            Logout
          </button>
        </header>

        <main className="layout ops-layout">
          {error ? <p className="error banner">{error}</p> : null}
          {status ? <p className="success banner">{status}</p> : null}

          <section className="panel admin-glass-panel">
            <h2>Campaign overview</h2>
            {loading || !counts ? (
              <p className="muted">Loading counts…</p>
            ) : (
              <div className="ops-stats">
                <div>
                  <span>Registered</span>
                  <strong>{counts.registered}</strong>
                </div>
                <div>
                  <span>Checked in</span>
                  <strong>{counts.checked_in}</strong>
                </div>
                <div>
                  <span>Reminders pending</span>
                  <strong>{counts.reminders_pending}</strong>
                </div>
                <div>
                  <span>Reminders sent</span>
                  <strong>{counts.reminders_sent}</strong>
                </div>
                <div>
                  <span>Certificates pending</span>
                  <strong>{counts.certificates_pending}</strong>
                </div>
                <div>
                  <span>Certificates sent</span>
                  <strong>{counts.certificates_sent}</strong>
                </div>
              </div>
            )}
          </section>

          <div className="ops-grid">
            <section className="panel admin-glass-panel">
              <h2>Reminders</h2>
              <p className="muted">
                Queue reminder emails for registrants who have not received one yet. Delivery runs via
                the outbox worker / cron.
              </p>
              <div className="ops-actions">
                <button type="button" disabled={Boolean(starting)} onClick={startReminders}>
                  {starting === 'reminder' ? 'Queuing…' : 'Send reminders'}
                </button>
                <button type="button" className="secondary" onClick={() => openPreview('reminder')}>
                  Preview email
                </button>
              </div>
            </section>

            <section className="panel admin-glass-panel">
              <h2>Certificates</h2>
              <p className="muted">
                Queue PDF certificates for checked-in participants who have not received one yet.
              </p>
              <div className="ops-actions">
                <button type="button" disabled={Boolean(starting)} onClick={startCertificates}>
                  {starting === 'certificate' ? 'Queuing…' : 'Send certificates'}
                </button>
                <button
                  type="button"
                  className="secondary"
                  onClick={() => openPreview('certificate')}
                >
                  Preview PDF
                </button>
              </div>
            </section>
          </div>

          <section className="panel admin-glass-panel">
            <h2>Active / latest job</h2>
            <JobCard job={activeJob} onRetry={handleRetry} retrying={retrying} />
            {!activeJob ? <p className="muted">No job started in this session yet.</p> : null}
          </section>

          <section className="panel admin-glass-panel">
            <h2>Recent jobs</h2>
            {recentJobs.length === 0 ? (
              <p className="muted">No jobs yet.</p>
            ) : (
              <div className="ops-job-list">
                {recentJobs.map((job) => (
                  <JobCard key={job.id} job={job} onRetry={handleRetry} retrying={retrying} />
                ))}
              </div>
            )}
          </section>
        </main>
      </div>
    </div>
  )
}

export default function Ops() {
  const [authed, setAuthed] = useState(Boolean(localStorage.getItem(`${OPS_STORAGE}_access`)))

  if (!authed) {
    return (
      <AdminLogin
        title="Ops login"
        subtitle="Sign in with the ops account to manage reminders and certificates."
        storagePrefix={OPS_STORAGE}
        onSuccess={() => setAuthed(true)}
      />
    )
  }

  return <OpsDashboard onLogout={() => setAuthed(false)} />
}
