import { useState } from 'react'
import { api, authHeader } from '../api'

export const CasesPage = () => {
  const [msg, setMsg] = useState('')
  const createDemo = async () => {
    const payload = { case_title:'데모사건', client_party_id:1, opponent_party_id:2, case_type:'송무', work_type:'CIV', assigned_partner_id:2, assigned_lawyer_id:3, retention_date:'2026-01-01', status:'진행', jurisdiction:'서울중앙지법', external_case_number:`AUTO-${Date.now()}`, internal_memo:'' }
    const { data } = await api.post('/cases', payload, { headers: authHeader() })
    setMsg(`생성: ${data.internal_case_number}`)
  }
  return <div><h3>사건</h3><button onClick={createDemo}>데모 사건 생성</button><p>{msg}</p></div>
}
