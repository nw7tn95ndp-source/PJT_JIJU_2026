import { useState } from 'react'
import { api, authHeader } from '../api'

export const ConflictPage = () => {
  const [query, setQuery] = useState('')
  const [rows, setRows] = useState([])
  const run = async () => {
    const { data } = await api.post('/conflicts/check', null, { params: { query }, headers: authHeader() })
    setRows(data)
  }
  return <div><h3>Conflict Check</h3><input value={query} onChange={e=>setQuery(e.target.value)} /><button onClick={run}>검색</button>{rows.map((r,i)=><div key={i}>{r.case_number} / {r.case_title}</div>)}</div>
}
