import { useState } from 'react'
import { api } from '../api'

export const LoginPage = () => {
  const [email, setEmail] = useState('admin@law.local')
  const [password, setPassword] = useState('Password123!')
  const [msg, setMsg] = useState('')
  const submit = async () => {
    const form = new URLSearchParams({ username: email, password })
    const { data } = await api.post('/auth/login', form)
    localStorage.setItem('token', data.access_token)
    setMsg('로그인 성공')
  }
  return <div><h3>로그인</h3><input value={email} onChange={e=>setEmail(e.target.value)}/><input type='password' value={password} onChange={e=>setPassword(e.target.value)}/><button onClick={submit}>Login</button><p>{msg}</p></div>
}
