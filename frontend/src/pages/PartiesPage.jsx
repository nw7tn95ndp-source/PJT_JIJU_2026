import { useEffect, useState } from 'react'
import { api, authHeader } from '../api'

export const PartiesPage = () => {
  const [rows, setRows] = useState([])
  useEffect(() => { api.get('/parties', { headers: authHeader() }).then(r => setRows(r.data)) }, [])
  return <div><h3>고객/상대방</h3>{rows.map(r => <div key={r.id}>{r.display_name} ({r.resident_id_masked})</div>)}</div>
}
