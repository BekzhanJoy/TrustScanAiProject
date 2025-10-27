import { useState, useEffect } from 'react';
import '@/App.css';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import axios from 'axios';
import { Toaster } from '@/components/ui/sonner';
import { toast } from 'sonner';
import LandingPage from '@/pages/LandingPage';
import Dashboard from '@/pages/Dashboard';
import ScanPage from '@/pages/ScanPage';
import ProfilePage from '@/pages/ProfilePage';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Setup axios defaults
axios.defaults.baseURL = API;

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [language, setLanguage] = useState('ru');

  const toastMessages = {
    ru: {
      loginSuccess: 'Вход выполнен успешно',
      loginError: 'Неверные учетные данные',
      registerSuccess: 'Регистрация прошла успешно',
      registerError: 'Ошибка регистрации',
      logoutSuccess: 'Вы вышли из системы',
      loading: 'Загрузка...'
    },
    en: {
      loginSuccess: 'Login successful',
      loginError: 'Invalid credentials',
      registerSuccess: 'Registration successful',
      registerError: 'Registration failed',
      logoutSuccess: 'Logged out successfully',
      loading: 'Loading...'
    },
    kz: {
      loginSuccess: 'Кіру сәтті аяқталды',
      loginError: 'Жарамсыз тіркелгі деректері',
      registerSuccess: 'Тіркеу сәтті аяқталды',
      registerError: 'Тіркеу қатесі',
      logoutSuccess: 'Жүйеден шықтыңыз',
      loading: 'Жүктелуде...'
    }
  };

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      fetchUser();
    } else {
      setLoading(false);
    }
  }, []);

  const fetchUser = async () => {
    try {
      const response = await axios.get('/auth/me');
      setUser(response.data);
    } catch (error) {
      localStorage.removeItem('token');
      delete axios.defaults.headers.common['Authorization'];
    } finally {
      setLoading(false);
    }
  };

  const login = async (email, password) => {
    try {
      const response = await axios.post('/auth/login', { email, password });
      localStorage.setItem('token', response.data.token);
      axios.defaults.headers.common['Authorization'] = `Bearer ${response.data.token}`;
      setUser(response.data.user);
      toast.success(toastMessages[language].loginSuccess);
      return true;
    } catch (error) {
      toast.error(toastMessages[language].loginError);
      return false;
    }
  };

  const register = async (email, password, fullName) => {
    try {
      const response = await axios.post('/auth/register', {
        email,
        password,
        full_name: fullName
      });
      localStorage.setItem('token', response.data.token);
      axios.defaults.headers.common['Authorization'] = `Bearer ${response.data.token}`;
      setUser(response.data.user);
      toast.success(toastMessages[language].registerSuccess);
      return true;
    } catch (error) {
      toast.error(toastMessages[language].registerError);
      return false;
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    delete axios.defaults.headers.common['Authorization'];
    setUser(null);
    toast.success(toastMessages[language].logoutSuccess);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-50">
        <div className="text-lg text-gray-600">
          {toastMessages[language].loading}
        </div>
      </div>
    );
  }

  return (
    <div className="App">
      <Toaster position="top-right" />
      <BrowserRouter>
        <Routes>
          <Route
            path="/"
            element={
              user ? (
                <Navigate to="/dashboard" replace />
              ) : (
                <LandingPage
                  login={login}
                  register={register}
                  language={language}
                  setLanguage={setLanguage}
                />
              )
            }
          />
          <Route
            path="/dashboard"
            element={
              user ? (
                <Dashboard user={user} logout={logout} language={language} setLanguage={setLanguage} />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route
            path="/scan"
            element={
              user ? (
                <ScanPage user={user} logout={logout} language={language} setLanguage={setLanguage} />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
          <Route
            path="/profile"
            element={
              user ? (
                <ProfilePage user={user} logout={logout} language={language} setLanguage={setLanguage} />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;