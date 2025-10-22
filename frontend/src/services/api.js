import axios from 'axios'

const api = axios.create({
  baseURL: '', // Use relative URLs to take advantage of Vite proxy
  withCredentials: true, // Send cookies with requests
})

api.interceptors.request.use((config)=>{
  // Attach auth headers or cookies if needed
  return config
})

// Add response interceptor to handle 401 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Redirect to login on unauthorized
      const currentPath = window.location.pathname
      if (currentPath !== '/') {
        localStorage.setItem('redirectAfterLogin', currentPath)
      }
      window.location.href = 'http://localhost:8000/auth/login'
    }
    return Promise.reject(error)
  }
)

export default api
