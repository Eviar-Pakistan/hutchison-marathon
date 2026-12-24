import { Link } from 'react-router-dom'

export default function Home() {
  return (
    <div className="landing-page">
      <div className="landing-hero">
        <div className="landing-copy">
          <p className="landing-kicker">HutchisonPort</p>
          <h1>Walkathon 2026</h1>
          <p className="landing-text">
            Register now for HutchisonPort Walkathon 2026. Fill the form, get your
            unique code by email, and show it at check-in on the event day.
          </p>
        </div>

        <div className="landing-action">
          <Link className="register-now" to="/register">Register Now</Link>
        </div>
      </div>
    </div>
  )
}
