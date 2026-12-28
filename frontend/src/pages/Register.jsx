import { useState } from 'react'
import { registerParticipant } from '../api.js'
import {
  formatCnic,
  normalizeName,
  validateCnic,
  validateContactNumber,
  validateEmail,
  validateFullName,
} from '../validation.js'

const initialForm = {
  full_name: '',
  contact_number: '',
  email: '',
  cnic: '',
}

export default function Register() {
  const [form, setForm] = useState(initialForm)
  const [errors, setErrors] = useState({})
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState(null)
  const [serverError, setServerError] = useState('')

  function updateField(name, value) {
    setForm((current) => ({ ...current, [name]: value }))
    setErrors((current) => ({ ...current, [name]: '' }))
    setServerError('')
  }

  function formatContactNumber(value) {
    const digits = (value || '').replace(/\D/g, '')
    const national = digits.startsWith('92') ? digits.slice(2) : digits.replace(/^0/, '')
    return `+92${national.slice(0, 10)}`
  }

  function handleContactFocus() {
    if (!form.contact_number.startsWith('+92')) {
      updateField('contact_number', '+92')
    }
  }

  function handleContactChange(value) {
    updateField('contact_number', formatContactNumber(value))
  }

  function handleCnicChange(value) {
    updateField('cnic', formatCnic(value))
  }

  function validate() {
    const nextErrors = {
      full_name: validateFullName(form.full_name),
      contact_number: validateContactNumber(form.contact_number),
      email: validateEmail(form.email),
      cnic: validateCnic(form.cnic),
    }
    setErrors(nextErrors)
    return !Object.values(nextErrors).some(Boolean)
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setResult(null)
    if (!validate()) return

    setSubmitting(true)
    try {
      const data = await registerParticipant({
        full_name: normalizeName(form.full_name),
        contact_number: form.contact_number.trim(),
        email: form.email.trim(),
        cnic: form.cnic.trim(),
      })
      setResult(data)
      setForm({ ...initialForm, contact_number: '+92' })
    } catch (error) {
      const fieldErrors = error.data && typeof error.data === 'object' ? error.data : {}
      setErrors({
        full_name: Array.isArray(fieldErrors.full_name) ? fieldErrors.full_name[0] : '',
        contact_number: Array.isArray(fieldErrors.contact_number) ? fieldErrors.contact_number[0] : '',
        email: Array.isArray(fieldErrors.email) ? fieldErrors.email[0] : '',
        cnic: Array.isArray(fieldErrors.cnic) ? fieldErrors.cnic[0] : '',
      })
      setServerError(error.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="reg-page">
      <img className="reg-bg" src="/1x/Main Gradient.png" alt="" />

      <div className="reg-sheet reg-sheet-top" aria-hidden="true">
        <img src="/1x/Top Banner.png" alt="" />
        <img src="/1x/Ribbon.png" alt="" />
        <img src="/1x/Main Logo.png" alt="" />
      </div>

      <div className={`reg-main${result ? ' reg-main-done' : ''}`}>
        {result ? (
          <div className="reg-done">
            <div className="reg-done-mark">
              <img className="reg-done-envelope" src="/1x/Envelop.png" alt="" />
              <div className="reg-done-panel">
                <img className="reg-done-shadow" src="/1x/Shaodw.png" alt="" />
                <p className="reg-done-copy">
                  The form has been submitted. Check your email for the code.
                </p>
              </div>
            </div>
            {result.email_sent ? null : (
              <p className="reg-error reg-error-banner">
                The confirmation email could not be sent.
              </p>
            )}
          </div>
        ) : (
          <>
            <p className="reg-lead">
              Enter your details below. After you register, a unique code will be sent to your email.
            </p>
            <form className="reg-card" onSubmit={handleSubmit} noValidate>
              <label>
                Name
                <input
                  name="full_name"
                  value={form.full_name}
                  onChange={(event) => updateField('full_name', event.target.value)}
                  placeholder="Enter you full name"
                  autoComplete="name"
                />
                {errors.full_name ? <span className="reg-error">{errors.full_name}</span> : null}
              </label>

              <label>
                Contact No
                <input
                  name="contact_number"
                  value={form.contact_number}
                  maxLength={13}
                  onFocus={handleContactFocus}
                  onChange={(event) => handleContactChange(event.target.value)}
                  placeholder="+92 312 1234567"
                  autoComplete="tel"
                  inputMode="tel"
                />
                {errors.contact_number ? <span className="reg-error">{errors.contact_number}</span> : null}
              </label>

              <label>
                Email Address
                <input
                  name="email"
                  type="email"
                  value={form.email}
                  onChange={(event) => updateField('email', event.target.value)}
                  placeholder="name@example.com"
                  autoComplete="email"
                />
                {errors.email ? <span className="reg-error">{errors.email}</span> : null}
              </label>

              <label>
                CNIC Number
                <input
                  name="cnic"
                  value={form.cnic}
                  maxLength={15}
                  onChange={(event) => handleCnicChange(event.target.value)}
                  placeholder="35202-1234567-1"
                  inputMode="numeric"
                  autoComplete="off"
                />
                {errors.cnic ? <span className="reg-error">{errors.cnic}</span> : null}
              </label>

              {serverError ? <p className="reg-error reg-error-banner">{serverError}</p> : null}

              <button type="submit" disabled={submitting}>
                {submitting ? 'Submitting...' : 'REGISTER NOW!'}
              </button>
            </form>
          </>
        )}
      </div>

      {result ? (
        <img
          className="reg-nishan"
          src="/1x/Nishan e Pakistan.png"
          alt="Nishan-e-Pakistan"
        />
      ) : (
        <div className="reg-sheet reg-sheet-bottom" aria-hidden="true">
          <img src="/1x/Building 2.png" alt="" />
          <img src="/1x/Bottom Banner 2.png" alt="" />
        </div>
      )}
    </main>
  )
}
