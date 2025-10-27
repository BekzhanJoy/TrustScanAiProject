import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Shield, LogOut, User, Mail, Calendar, BarChart3, TrendingUp, AlertCircle, Search } from 'lucide-react';
import { toast } from 'sonner';

const ProfilePage = ({ user, logout, language, setLanguage }) => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  const texts = {
    ru: {
      profile: 'Профиль',
      personalInfo: 'Личная информация',
      fullName: 'Полное имя',
      email: 'Email',
      memberSince: 'Участник с',
      statistics: 'Статистика',
      totalScans: 'Всего проверок',
      averageScore: 'Средний балл',
      riskDistribution: 'Распределение рисков',
      scanTypes: 'Типы проверок',
      lowRisk: 'Низкий риск',
      mediumRisk: 'Средний риск',
      highRisk: 'Высокий риск',
      analyze: 'Проверить',
      logout: 'Выйти',
      dashboard: 'Панель управления',
      scanTypeNames: {
        shop: 'Магазины',
        instagram: 'Instagram',
        telegram: 'Telegram',
        whatsapp: 'WhatsApp',
        vk: 'VK',
        facebook: 'Facebook',
        twitter: 'Twitter',
        tiktok: 'TikTok'
      }
    },
    en: {
      profile: 'Profile',
      personalInfo: 'Personal Information',
      fullName: 'Full Name',
      email: 'Email',
      memberSince: 'Member Since',
      statistics: 'Statistics',
      totalScans: 'Total Scans',
      averageScore: 'Average Score',
      riskDistribution: 'Risk Distribution',
      scanTypes: 'Scan Types',
      lowRisk: 'Low Risk',
      mediumRisk: 'Medium Risk',
      highRisk: 'High Risk',
      analyze: 'Analyze',
      logout: 'Logout',
      dashboard: 'Dashboard',
      scanTypeNames: {
        shop: 'Shops',
        instagram: 'Instagram',
        telegram: 'Telegram',
        whatsapp: 'WhatsApp',
        vk: 'VK',
        facebook: 'Facebook',
        twitter: 'Twitter',
        tiktok: 'TikTok'
      }
    },
    kz: {
      profile: 'Профиль',
      personalInfo: 'Жеке ақпарат',
      fullName: 'Толық аты-жөні',
      email: 'Email',
      memberSince: 'Мүше болғалы',
      statistics: 'Статистика',
      totalScans: 'Барлық тексерулер',
      averageScore: 'Орташа балл',
      riskDistribution: 'Тәуекелдерді бөлу',
      scanTypes: 'Тексеру түрлері',
      lowRisk: 'Төмен тәуекел',
      mediumRisk: 'Орташа тәуекел',
      highRisk: 'Жоғары тәуекел',
      analyze: 'Тексеру',
      logout: 'Шығу',
      dashboard: 'Басқару тақтасы',
      scanTypeNames: {
        shop: 'Дүкендер',
        instagram: 'Instagram',
        telegram: 'Telegram',
        whatsapp: 'WhatsApp',
        vk: 'VK',
        facebook: 'Facebook',
        twitter: 'Twitter',
        tiktok: 'TikTok'
      }
    }
  };

  const t = texts[language];

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get('/stats');
      setStats(response.data);
    } catch (error) {
      toast.error(language === 'ru' ? 'Ошибка загрузки данных' : language === 'kz' ? 'Деректерді жүктеу қатесі' : 'Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    if (language === 'ru') return date.toLocaleDateString('ru-RU', options);
    if (language === 'kz') return date.toLocaleDateString('kk-KZ', options);
    return date.toLocaleDateString('en-US', options);
  };

  return (
    <div className="profile-page">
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
              onClick={() => navigate('/dashboard')}
              className="dashboard-btn"
              data-testid="header-dashboard-btn"
            >
              <BarChart3 className="btn-icon" />
              {t.dashboard}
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
      <main className="profile-main">
        <div className="profile-container">
          <h1 className="page-title" data-testid="profile-title">{t.profile}</h1>

          <div className="profile-grid">
            {/* Personal Information Card */}
            <Card className="info-card" data-testid="personal-info-card">
              <div className="card-header">
                <User className="card-icon" />
                <h2 className="card-title">{t.personalInfo}</h2>
              </div>
              <div className="info-list">
                <div className="info-item">
                  <span className="info-label">{t.fullName}:</span>
                  <span className="info-value" data-testid="user-fullname">{user.full_name}</span>
                </div>
                <div className="info-item">
                  <Mail className="info-icon" />
                  <span className="info-label">{t.email}:</span>
                  <span className="info-value" data-testid="user-email">{user.email}</span>
                </div>
                <div className="info-item">
                  <Calendar className="info-icon" />
                  <span className="info-label">{t.memberSince}:</span>
                  <span className="info-value" data-testid="member-since">
                    {formatDate(user.created_at)}
                  </span>
                </div>
              </div>
            </Card>

            {/* Statistics Card */}
            {loading ? (
              <Card className="stats-card">
                <div className="loading-state">
                  {language === 'ru' ? 'Загрузка...' : language === 'kz' ? 'Жүктелуде...' : 'Loading...'}
                </div>
              </Card>
            ) : stats ? (
              <Card className="stats-card" data-testid="stats-card">
                <div className="card-header">
                  <BarChart3 className="card-icon" />
                  <h2 className="card-title">{t.statistics}</h2>
                </div>

                <div className="stats-grid">
                  <div className="stat-box" data-testid="total-scans-box">
                    <div className="stat-icon-wrapper">
                      <Search className="stat-icon" />
                    </div>
                    <div className="stat-content">
                      <div className="stat-label">{t.totalScans}</div>
                      <div className="stat-value">{stats.total_scans}</div>
                    </div>
                  </div>

                  <div className="stat-box" data-testid="avg-score-box">
                    <div className="stat-icon-wrapper">
                      <TrendingUp className="stat-icon" />
                    </div>
                    <div className="stat-content">
                      <div className="stat-label">{t.averageScore}</div>
                      <div className="stat-value">{stats.average_score}/100</div>
                    </div>
                  </div>
                </div>

                {/* Risk Distribution */}
                <div className="risk-section">
                  <h3 className="section-subtitle">{t.riskDistribution}</h3>
                  <div className="risk-bars" data-testid="risk-distribution">
                    <div className="risk-bar-item">
                      <span className="risk-bar-label">{t.lowRisk}</span>
                      <div className="risk-bar-track">
                        <div
                          className="risk-bar-fill risk-low"
                          style={{ width: `${(stats.risk_distribution.low / stats.total_scans) * 100 || 0}%` }}
                        ></div>
                      </div>
                      <span className="risk-bar-count">{stats.risk_distribution.low}</span>
                    </div>
                    <div className="risk-bar-item">
                      <span className="risk-bar-label">{t.mediumRisk}</span>
                      <div className="risk-bar-track">
                        <div
                          className="risk-bar-fill risk-medium"
                          style={{ width: `${(stats.risk_distribution.medium / stats.total_scans) * 100 || 0}%` }}
                        ></div>
                      </div>
                      <span className="risk-bar-count">{stats.risk_distribution.medium}</span>
                    </div>
                    <div className="risk-bar-item">
                      <span className="risk-bar-label">{t.highRisk}</span>
                      <div className="risk-bar-track">
                        <div
                          className="risk-bar-fill risk-high"
                          style={{ width: `${(stats.risk_distribution.high / stats.total_scans) * 100 || 0}%` }}
                        ></div>
                      </div>
                      <span className="risk-bar-count">{stats.risk_distribution.high}</span>
                    </div>
                  </div>
                </div>

                {/* Scan Types Distribution */}
                {Object.keys(stats.scan_type_distribution).length > 0 && (
                  <div className="scan-types-section">
                    <h3 className="section-subtitle">{t.scanTypes}</h3>
                    <div className="scan-type-list" data-testid="scan-type-distribution">
                      {Object.entries(stats.scan_type_distribution).map(([type, count]) => (
                        <div key={type} className="scan-type-item">
                          <span className="scan-type-name">{t.scanTypeNames[type] || type}</span>
                          <span className="scan-type-count">{count}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </Card>
            ) : null}
          </div>
        </div>
      </main>
    </div>
  );
};

export default ProfilePage;
