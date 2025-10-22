import { createContext, useContext, useState, useEffect } from 'react'
import api from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Check for auth success in URL params
    const params = new URLSearchParams(window.location.search)
    const authSuccess = params.get('auth')
    const email = params.get('email')
    
    if (authSuccess === 'success' && email) {
      setUserData({ email })
      // Clean up URL
      window.history.replaceState({}, '', window.location.pathname)
    } else {
      // Check if user data is stored in localStorage
      const storedUser = localStorage.getItem('user')
      if (storedUser) {
        try {
          setUser(JSON.parse(storedUser))
        } catch (e) {
          localStorage.removeItem('user')
        }
      }
    }
    setLoading(false)
  }, [])

  const login = () => {
    // Redirect to backend OAuth flow
    window.location.href = 'http://localhost:8000/auth/login'
  }

  const logout = async () => {
    try {
      await api.post('/auth/logout')
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      setUser(null)
      localStorage.removeItem('user')
    }
  }

  const setUserData = (userData) => {
    setUser(userData)
    localStorage.setItem('user', JSON.stringify(userData))
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, setUserData }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}
