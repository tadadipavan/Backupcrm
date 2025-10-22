import { useEffect, useState } from 'react'
import api from '../services/api'

export default function Messages(){
  const [items, setItems] = useState([])
  useEffect(()=>{
    api.get('/api/messages').then(r=> setItems(r.data.items || [])).catch(()=>{})
  },[])
  return (
    <div>
      <h2 className="text-xl font-semibold mb-3">Inbox</h2>
      <ul className="divide-y">
        {items.map(m => (
          <li key={m.id} className="py-3">
            <div className="font-medium">{m.sender} → {m.receiver}</div>
            <div className="text-gray-700">{m.subject}</div>
          </li>
        ))}
      </ul>
    </div>
  )
}
