import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import useAuthStore from '../../store/useAuthStore'

const Login = () => {
  const navigate = useNavigate()
  const { login, token, loading, error, clearError } = useAuthStore()
  const [formState, setFormState] = useState({ email: '', password: '' })

  if (token) {
    return <Navigate to="/" replace />
  }

  const handleChange = (e) => {
    const { name, value } = e.target
    clearError()
    setFormState((prev) => ({ ...prev, [name]: value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      await login(formState)
      navigate('/')
    } catch (err) {
      console.error('Login failed', err)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="max-w-md w-full bg-white shadow-lg rounded-xl p-8">
        <h1 className="text-3xl font-bold text-center text-primary-600 mb-6">Вход в RackStack</h1>
        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
            <input
              type="email"
              name="email"
              value={formState.email}
              onChange={handleChange}
              required
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Пароль</label>
            <input
              type="password"
              name="password"
              value={formState.password}
              onChange={handleChange}
              required
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-3 py-2 rounded text-sm">
              {error}
            </div>
          )}
          <button
            type="submit"
            disabled={loading}
            className={`w-full py-2 px-4 rounded-md text-white font-medium transition ${
              loading ? 'bg-primary-300 cursor-not-allowed' : 'bg-primary-600 hover:bg-primary-700'
            }`}
          >
            {loading ? 'Входим...' : 'Войти'}
          </button>
        </form>
        <p className="text-sm text-gray-600 text-center mt-4">
          Нет аккаунта?{' '}
          <Link to="/register" className="text-primary-600 hover:text-primary-700">
            Зарегистрироваться
          </Link>
        </p>
      </div>
    </div>
  )
}

export default Login
