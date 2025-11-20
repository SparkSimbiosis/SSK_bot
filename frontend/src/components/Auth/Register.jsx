import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import useAuthStore from '../../store/useAuthStore'

const Register = () => {
  const navigate = useNavigate()
  const { register, token, loading, error, clearError } = useAuthStore()
  const [formState, setFormState] = useState({ email: '', password: '', full_name: '' })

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
      await register(formState)
      navigate('/')
    } catch (err) {
      console.error('Registration failed', err)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="max-w-md w-full bg-white shadow-lg rounded-xl p-8">
        <h1 className="text-3xl font-bold text-center text-primary-600 mb-6">Регистрация</h1>
        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Полное имя</label>
            <input
              type="text"
              name="full_name"
              value={formState.full_name}
              onChange={handleChange}
              placeholder="Иван Иванов"
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>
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
            {loading ? 'Создаем...' : 'Зарегистрироваться'}
          </button>
        </form>
        <p className="text-sm text-gray-600 text-center mt-4">
          Уже зарегистрированы?{' '}
          <Link to="/login" className="text-primary-600 hover:text-primary-700">
            Войти
          </Link>
        </p>
      </div>
    </div>
  )
}

export default Register
