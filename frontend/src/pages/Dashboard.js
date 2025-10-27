import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Shield, LogOut, Plus, Clock, User, Search } from 'lucide-react';
import { toast } from 'sonner';

const Dashboard = ({ user, logout, language, setLanguage }) => {
  const [scans, setScans] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  const texts = {
    ru: {
      dashboard: 'Панель управления',
      welcome: 'Добро пожаловать',
      newScan: 'Новая проверка',
      recentScans: 'Последние проверки',
      noScans: 'У вас пока нет проверок',
      analyze: 'Проверить',
      profile: 'Профиль',
      scanTypes: {
        shop: 'Магазин',
        instagram: 'Instagram',
        telegram: 'Telegram',
        whatsapp: 'WhatsApp',
        vk: 'VK',
        facebook: 'Facebook',
        twitter: 'Twitter',
        tiktok: 'TikTok'
      },
      riskLevels: {
        low: 'Низкий риск',
        medium: 'Средний риск',
        high: 'Высокий риск'
      },
      logout: 'Выйти',
      loading: 'Загрузка...',
      loadError: 'Ошибка загрузки данных'
    },
    en: {
      dashboard: 'Dashboard',
      welcome: 'Welcome',
      newScan: 'New Scan',
      recentScans: 'Recent Scans',
      noScans: 'You have no scans yet',
      analyze: 'Analyze',
      profile: 'Profile',
      scanTypes: {
        shop: 'Shop',
        instagram: 'Instagram',
        telegram: 'Telegram',
        whatsapp: 'WhatsApp',
        vk: 'VK',
        facebook: 'Facebook',
        twitter: 'Twitter',
        tiktok: 'TikTok'
      },
      riskLevels: {
        low: 'Low Risk',
        medium: 'Medium Risk',
        high: 'High Risk'
      },
      logout: 'Logout',
      loading: 'Loading...',
      loadError: 'Failed to load data'
    },
    kz: {
      dashboard: 'Басқару тақтасы',
      welcome: 'Қош келдіңіз',
      newScan: 'Жаңа тексеру',
      recentScans: 'Соңғы тексерулер',
      noScans: 'Сізде әлі тексерулер жоқ',
      analyze: 'Тексеру',
      profile: 'Профиль',
      scanTypes: {
        shop: 'Дүкен',
        instagram: 'Instagram',
        telegram: 'Telegram',
        whatsapp: 'WhatsApp',
        vk: 'VK',
        facebook: 'Facebook',
        twitter: 'Twitter',
        tiktok: 'TikTok'
      },
      riskLevels: {
        low: 'Төмен тәуекел',
        medium: 'Орташа тәуекел',
        high: 'Жоғары тәуекел'
      },
      logout: 'Шығу',
      loading: 'Жүктелуде...',
      loadError: 'Деректерді жүктеу қатесі'
    }
  };

  const t = texts[language];

  useEffect(() => {
    fetchScans();
  }, []);

  const fetchScans = async () => {
    try {
      const response = await axios.get('/scans');
      setScans(response.data);
    } catch (error) {
      toast.error(t.loadError);
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (level) => {
    switch (level) {
      case 'low':
        return 'risk-low';
      case 'medium':
        return 'risk-medium';
      case 'high':
        return 'risk-high';
      default:
        return 'risk-medium';
    }
  };

  return (
    <div className="dashboard-page">
      {/* Header */}
      <header className="dashboard-header">
        <div className="header-content">
          <div className="logo-section">
            <Shield className="logo-icon" />
            <span className="logo-text">TrustScan AI</span>
          </div>
          <div className="header-actions">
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
            <Button
              onClick={() => navigate('/scan')}
              className="analyze-btn"
              data-testid="header-analyze-btn"
            >
              <Search className="btn-icon" />
              {t.analyze}
            </Button>
            <Button
              variant="outline"
              onClick={() => navigate('/profile')}
              className="profile-btn"
              data-testid="header-profile-btn"
            >
              <User className="btn-icon" />
              {t.profile}
            </Button>
            <Button
              variant="outline"
              onClick={logout}
              className="logout-btn"
              data-testid="logout-btn"
            >
              <LogOut className="btn-icon" />
              {t.logout}
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="dashboard-main">
        <div className="dashboard-container">
          <div className="welcome-section">
            <h1 className="welcome-title" data-testid="welcome-title">
              {t.welcome}, {user.full_name}
            </h1>
            <Button
              onClick={() => navigate('/scan')}
              size="lg"
              className="new-scan-btn"
              data-testid="new-scan-btn"
            >
              <Plus className="btn-icon" />
              {t.newScan}
            </Button>
          </div>

          <div className="scans-section">
            <h2 className="section-title" data-testid="recent-scans-title">{t.recentScans}</h2>

            {loading ? (
              <div className="loading-state" data-testid="loading-state">
                {t.loading}
              </div>
            ) : scans.length === 0 ? (
              <Card className="empty-state" data-testid="empty-state">
                <p className="empty-text">{t.noScans}</p>
              </Card>
            ) : (
              <div className="scans-grid">
                {scans.map((scan) => (
                  <Card key={scan.id} className="scan-card" data-testid={`scan-card-${scan.id}`}>
                    <div className="scan-card-header">
                      <div className="scan-type" data-testid={`scan-type-${scan.id}`}>
                        {t.scanTypes[scan.scan_type] || scan.scan_type}
                      </div>
                      <div className={`risk-badge ${getRiskColor(scan.risk_level)}`} data-testid={`risk-level-${scan.id}`}>
                        {t.riskLevels[scan.risk_level]}
                      </div>
                    </div>

                    <div className="scan-url" data-testid={`scan-url-${scan.id}`}>{scan.url}</div>

                    <div className="scan-score">
                      <div className="score-circle" data-testid={`trust-score-${scan.id}`}>
                        <span className="score-value">{scan.trust_score}</span>
                        <span className="score-label">/100</span>
                      </div>
                    </div>

                    <div className="scan-footer">
                      <Clock className="footer-icon" />
                      <span className="scan-date" data-testid={`scan-date-${scan.id}`}>
                        {new Date(scan.created_at).toLocaleDateString(
                          language === 'ru' ? 'ru-RU' : language === 'kz' ? 'kk-KZ' : 'en-US'
                        )}
                      </span>
                    </div>
                  </Card>
                ))}
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
};

export default Dashboard;