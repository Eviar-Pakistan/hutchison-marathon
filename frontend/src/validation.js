const NAME_RE = /^[A-Za-z]+(?: [A-Za-z]+)*$/
const EMAIL_RE = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/

export function normalizeName(value) {
  return (value || '').trim().replace(/\s+/g, ' ')
}

export function validateFullName(value) {
  const name = normalizeName(value)
  if (!name) return 'Name is required.'
  if (name.length < 2 || name.length > 150) return 'Name must be between 2 and 150 characters.'
  if (!NAME_RE.test(name)) return 'Name can only contain letters and spaces.'
  return ''
}

export function validateEmail(value) {
  const email = (value || '').trim()
  if (!email) return 'Email address is required.'
  if (!EMAIL_RE.test(email)) return 'Enter a valid email address.'
  return ''
}

export function formatCnic(value) {
  const digits = (value || '').replace(/\D/g, '').slice(0, 13)
  if (digits.length <= 5) return digits
  if (digits.length <= 12) return `${digits.slice(0, 5)}-${digits.slice(5)}`
  return `${digits.slice(0, 5)}-${digits.slice(5, 12)}-${digits.slice(12)}`
}

export function validateCnic(value) {
  const cnic = (value || '').replace(/\D/g, '')
  if (!cnic) return 'CNIC number is required.'
  if (cnic.length !== 13) return 'CNIC must be 13 digits, for example 35202-1234567-1.'
  return ''
}

export function validateContactNumber(value) {
  const raw = (value || '').trim()
  if (!raw || raw === '+92') return 'Contact number is required.'

  const compact = raw.replace(/[^\d+]/g, '')
  if (compact.startsWith('+92')) {
    const national = compact.slice(3).replace(/\D/g, '')
    if (national.length === 10 && national.startsWith('3')) return ''
    return 'Enter 10 digits after +92, for example +923001234567.'
  }

  return 'Contact number must start with +92, for example +923001234567.'
}
