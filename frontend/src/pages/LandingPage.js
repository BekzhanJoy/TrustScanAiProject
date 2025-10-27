import React, { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card } from '@/components/ui/card';
import { Shield, CheckCircle } from 'lucide-react';

const LandingPage = ({ login, register, language, setLanguage }) => {
  const [showAuth, setShowAuth] = useState(false);
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    fullName: ''
  });

  const texts = {
    ru: {
      title: 'TrustScan AI',
      subtitle: 'Проверьте надежность онлайн-магазинов и социальных аккаунтов',
      features: [
        'Проверка онлайн-магазинов',
        'Анализ социальных сетей',
        'Отчеты о рисках',
        'История проверок'
      ],
      getStarted: 'Начать',
      login: 'Войти',
      register: 'Регистрация',
      email: 'Email',
      password: 'Пароль',
      fullName: 'Полное имя',
      noAccount: 'Нет аккаунта?',
      haveAccount: 'Есть аккаунт?',
      signUp: 'Зарегистрироваться',
      signIn: 'Войти'
    },
    en: {
      title: 'TrustScan AI',
      subtitle: 'Verify the reliability of online shops and social accounts',
      features: [
        'Check online shops',
        'Analyze social media',
        'Risk reports',
        'Scan history'
      ],
      getStarted: 'Get Started',
      login: 'Login',
      register: 'Register',
      email: 'Email',
      password: 'Password',
      fullName: 'Full Name',
      noAccount: "Don't have an account?",
      haveAccount: 'Already have an account?',
      signUp: 'Sign Up',
      signIn: 'Sign In'
    },
    kz: {
      title: 'TrustScan AI',
      subtitle: 'Интернет дүкендері мен әлеуметтік аккаунттардың сенімділігін тексеріңіз',
      features: [
        'Интернет дүкендерін тексеру',
        'Әлеуметтік желілерді талдау',
        'Тәуекел есептері',
        'Тексеру тарихы'
      ],
      getStarted: 'Бастау',
      login: 'Кіру',
      register: 'Тіркелу',
      email: 'Email',
      password: 'Құпия сөз',
      fullName: 'Толық аты',
      noAccount: 'Аккаунт жоқ па?',
      haveAccount: 'Аккаунт бар ма?',
      signUp: 'Тіркелу',
      signIn: 'Кіру'
    }
  };

  const t = texts[language];

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (isLogin) {
      await login(formData.email, formData.password);
    } else {
      await register(formData.email, formData.password, formData.fullName);
    }
  };

  return (
    <div className="landing-page">
      {/* Header */}
      <header className="landing-header">
        <div className="header-content">
          <div className="logo-section">
            <Shield className="logo-icon" />
            <span className="logo-text">{t.title}</span>
          </div>
          <div className="lang-switcher">
            <button
              className={`lang-btn ${language === 'ru' ? 'active' : ''}`}
              onClick={() => setLanguage('ru')}
              data-testid="lang-btn-ru"
            >
              RU
            </button>
            <button
              className={`lang-btn ${language === 'en' ? 'active' : ''}`}
              onClick={() => setLanguage('en')}
              data-testid="lang-btn-en"
            >
              EN
            </button>
            <button
              className={`lang-btn ${language === 'kz' ? 'active' : ''}`}
              onClick={() => setLanguage('kz')}
              data-testid="lang-btn-kz"
            >
              KZ
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      {!showAuth ? (
        <section className="hero-section">
          <div className="hero-content">
            <h1 className="hero-title" data-testid="hero-title">{t.title}</h1>
            <p className="hero-subtitle" data-testid="hero-subtitle">{t.subtitle}</p>

            <div className="features-grid">
              {t.features.map((feature, index) => (
                <div className="feature-card" key={index} data-testid={`feature-card-${index}`}>
                  <CheckCircle className="feature-icon" />
                  <span className="feature-text">{feature}</span>
                </div>
              ))}
            </div>

            <Button
              className="cta-button"
              size="lg"
              onClick={() => setShowAuth(true)}
              data-testid="get-started-btn"
            >
              {t.getStarted}
            </Button>
          </div>
        </section>
      ) : (
        <section className="auth-section">
          <Card className="auth-card" data-testid="auth-card">
            <div className="auth-header">
              <h2 className="auth-title" data-testid="auth-title">
                {isLogin ? t.login : t.register}
              </h2>
            </div>

            <form onSubmit={handleSubmit} className="auth-form">
              {!isLogin && (
                <div className="form-group">
                  <Label htmlFor="fullName">{t.fullName}</Label>
                  <Input
                    id="fullName"
                    type="text"
                    value={formData.fullName}
                    onChange={(e) =>
                      setFormData({ ...formData, fullName: e.target.value })
                    }
                    required
                    data-testid="input-fullname"
                  />
                </div>
              )}

              <div className="form-group">
                <Label htmlFor="email">{t.email}</Label>
                <Input
                  id="email"
                  type="email"
                  value={formData.email}
                  onChange={(e) =>
                    setFormData({ ...formData, email: e.target.value })
                  }
                  required
                  data-testid="input-email"
                />
              </div>

              <div className="form-group">
                <Label htmlFor="password">{t.password}</Label>
                <Input
                  id="password"
                  type="password"
                  value={formData.password}
                  onChange={(e) =>
                    setFormData({ ...formData, password: e.target.value })
                  }
                  required
                  data-testid="input-password"
                />
              </div>

              <Button type="submit" className="submit-btn" data-testid="submit-auth-btn">
                {isLogin ? t.signIn : t.signUp}
              </Button>
            </form>

            <div className="auth-switch">
              <span className="auth-switch-text">
                {isLogin ? t.noAccount : t.haveAccount}
              </span>
              <button
                className="auth-switch-btn"
                onClick={() => setIsLogin(!isLogin)}
                data-testid="toggle-auth-btn"
              >
                {isLogin ? t.signUp : t.signIn}
              </button>
            </div>
          </Card>
        </section>
      )}
    </div>
  );
};

export default LandingPage;