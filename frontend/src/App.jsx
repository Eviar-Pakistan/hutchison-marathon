import { useState } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import AdminDashboard from './pages/AdminDashboard.jsx'
import AdminLogin from './pages/AdminLogin.jsx'
import Home from './pages/Home.jsx'
import Ops from './pages/Ops.jsx'
import Register from './pages/Register.jsx'

function AdminPage() {
  const [authed, setAuthed] = useState(Boolean(localStorage.getItem('hpw_admin_access')))

  if (!authed) {
    return <AdminLogin onSuccess={() => setAuthed(true)} />
  }

  return <AdminDashboard onLogout={() => setAuthed(false)} />
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/register" element={<Register />} />
      <Route path="/admin" element={<AdminPage />} />
      <Route path="/admin/login" element={<Navigate to="/admin" replace />} />
      <Route path="/ops" element={<Ops />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
