import { Link } from 'react-router-dom'

export default function Home() {
  return (
    <div className="landing-page">
      <div className="landing-hero">
        <div className="landing-scene" aria-label="Walkathon landing">
          <img className="lp-bg" src="/background.png" alt="" />

          <img className="lp-top" src="/top.png" alt="" />
          <img className="lp-left-layer" src="/left_layer.png" alt="" />
          <img className="lp-right-layer" src="/right_layer.png" alt="" />
          <img className="lp-center-top" src="/center_top.png" alt="Hutchison Ports Walkathon 2027 Pakistan" />
       

          <p className="lp-tagline">Walk Together, Grow Together</p>

          <img className="lp-bottom-left" src="/bottom_left.png" alt="" />
          <img className="lp-bottom-center" src="/bottom_center.png" alt="" />
          <img className="lp-bottom-right" src="/bottom_right.png" alt="" />
        </div>

        <div className="landing-action">
          <Link className="register-now" to="/register">Register Now</Link>
        </div>
      </div>
    </div>
  )
}
