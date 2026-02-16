import React from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Link, Route, Routes } from 'react-router-dom'
import { LoginPage } from './pages/LoginPage'
import { PartiesPage } from './pages/PartiesPage'
import { CasesPage } from './pages/CasesPage'
import { ConflictPage } from './pages/ConflictPage'

const App = () => (
  <BrowserRouter>
    <nav style={{display:'flex',gap:12}}><Link to='/'>Login</Link><Link to='/parties'>고객</Link><Link to='/cases'>사건</Link><Link to='/conflicts'>Conflict</Link></nav>
    <Routes>
      <Route path='/' element={<LoginPage />} />
      <Route path='/parties' element={<PartiesPage />} />
      <Route path='/cases' element={<CasesPage />} />
      <Route path='/conflicts' element={<ConflictPage />} />
    </Routes>
  </BrowserRouter>
)

createRoot(document.getElementById('root')).render(<App />)
