import { Routes, Route, NavLink } from 'react-router-dom'
import { useAuth } from './context/AuthContext'
import Dashboard from './pages/Dashboard'
import Messages from './pages/Messages'
import Candidates from './pages/Candidates'
import Cases from './pages/Cases'
import Settings from './pages/Settings'
import IntakeForm from './pages/IntakeForm'

export default function App(){
  console.log('App component loading...')
  const { user, login, logout, loading } = useAuth()
  console.log('App state:', { user, loading })

  if (loading) {
    console.log('App is in loading state')
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-gray-500">Loading...</div>
      </div>
    )
  }

  console.log('App rendering main interface')
  return (
    <div className="min-h-screen flex bg-gray-50">
      <aside className="w-64 bg-white border-r">
        <div className="p-4 text-xl font-bold">CRM</div>
        <nav className="flex flex-col gap-1 p-2">
          <NavLink className="px-3 py-2 rounded hover:bg-gray-100" to="/">Dashboard</NavLink>
          <NavLink className="px-3 py-2 rounded hover:bg-gray-100" to="/candidates">Candidates</NavLink>
          <NavLink className="px-3 py-2 rounded hover:bg-gray-100" to="/messages">Messages</NavLink>
          <NavLink className="px-3 py-2 rounded hover:bg-gray-100" to="/cases">Cases</NavLink>
          <NavLink className="px-3 py-2 rounded hover:bg-gray-100" to="/settings">Settings</NavLink>
        </nav>
      </aside>
      <main className="flex-1">
        <header className="h-14 border-b bg-white flex items-center justify-between px-4">
          <div className="font-semibold">FastAPI CRM</div>
          <div className="flex items-center gap-4">
            {user ? (
              <>
                <span className="text-sm text-gray-600">{user.email}</span>
                <button
                  onClick={logout}
                  className="px-4 py-2 text-sm bg-gray-100 hover:bg-gray-200 rounded"
                >
                  Logout
                </button>
              </>
            ) : (
              <button
                onClick={login}
                className="px-4 py-2 text-sm bg-blue-600 hover:bg-blue-700 text-white rounded"
              >
                Sign in with Microsoft
              </button>
            )}
          </div>
        </header>
        <div className="p-4">
          <Routes>
            <Route path="/" element={<Dashboard/>} />
            <Route path="/messages" element={<Messages/>} />
            <Route path="/candidates" element={<Candidates/>} />
            <Route path="/cases" element={<Cases/>} />
            <Route path="/settings" element={<Settings/>} />
            <Route path="/intake" element={<IntakeForm/>} />
          </Routes>
        </div>
      </main>
    </div>
  )
}
