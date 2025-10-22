import { useEffect, useState } from 'react'
import api from '../services/api'

export default function Candidates(){
  const [items, setItems] = useState([])
  useEffect(()=>{
    api.get('/api/candidates').then(r=> setItems(r.data.items || [])).catch(()=>{})
  },[])
  return (
    <div>
      <h2 className="text-xl font-semibold mb-3">Candidates</h2>
      <table className="min-w-full bg-white">
        <thead>
          <tr className="text-left border-b">
            <th className="p-2">Name</th>
            <th className="p-2">Email</th>
            <th className="p-2">Title</th>
          </tr>
        </thead>
        <tbody>
          {items.map(c => (
            <tr key={c.id} className="border-b">
              <td className="p-2">{c.name}</td>
              <td className="p-2">{c.email}</td>
              <td className="p-2">{c.title}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
