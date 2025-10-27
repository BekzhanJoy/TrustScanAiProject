import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card } from '@/components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Shield, LogOut, ArrowLeft, Search } from 'lucide-react';
import { toast } from 'sonner';

const ScanPage = ({ user, logout, language, setLanguage }) => {
  const [scanType, setScanType] = useState('shop');
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const navigate = useNavigate();

  const texts = {
    ru: {
      newScan: 'Новая проверка',
      scanType: 'Тип проверки',
      urlLabel: 'URL или username',
      scanButton: 'Проверить',
      backToDashboard: 'Назад к панели',
      results: 'Результаты проверки',
      trustScore: 'Оценка доверия',
      riskLevel: 'Уровень риска',
      details: 'Детали анализа',
      logout: 'Выйти',
      scanTypes: {
        shop: 'Онлайн-магазин',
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
      placeholders: {
        shop: 'https://example-shop.com',
        instagram: 'https://instagram.com/username',
        telegram: 'https://t.me/username',
        whatsapp: 'https://wa.me/...',
        vk: 'https://vk.com/username',
        facebook: 'https://facebook.com/username',
        twitter: 'https://twitter.com/username',
        tiktok: 'https://tiktok.com/@username'
      }
    },
    en: {
      newScan: 'New Scan',
      scanType: 'Scan Type',
      urlLabel: 'URL or username',
      scanButton: 'Scan',
      backToDashboard: 'Back to Dashboard',
      results: 'Scan Results',
      trustScore: 'Trust Score',
      riskLevel: 'Risk Level',
      details: 'Analysis Details',
      logout: 'Logout',
      scanTypes: {
        shop: 'Online Shop',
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
      placeholders: {
        shop: 'https://example-shop.com',
        instagram: 'https://instagram.com/username',
        telegram: 'https://t.me/username',
        whatsapp: 'https://wa.me/...',
        vk: 'https://vk.com/username',
        facebook: 'https://facebook.com/username',
        twitter: 'https://twitter.com/username',
        tiktok: 'https://tiktok.com/@username'
      }
    }
  };

  const t = texts[language];

  const handleScan = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      const response = await axios.post('/scan', {
        scan_type: scanType,
        url: url
      });
      setResult(response.data);
      toast.success(language === 'ru' ? 'Проверка завершена' : 'Scan completed');
    } catch (error) {
      toast.error(language === 'ru' ? 'Ошибка проверки' : 'Scan failed');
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
    <div className="scan-page">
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
              <button className="lang-btn disabled" disabled data-testid="lang-btn-kz">
                KZ
              </button>
            </div>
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
      <main className="scan-main">
        <div className="scan-container">
          <Button
            variant="ghost"
            onClick={() => navigate('/dashboard')}
            className="back-btn"
            data-testid="back-btn"
          >
            <ArrowLeft className="btn-icon" />
            {t.backToDashboard}
          </Button>

          <Card className="scan-form-card">
            <h1 className="scan-title" data-testid="scan-title">{t.newScan}</h1>

            <form onSubmit={handleScan} className="scan-form">
              <div className="form-group">
                <Label htmlFor="scanType">{t.scanType}</Label>
                <Select value={scanType} onValueChange={setScanType}>
                  <SelectTrigger data-testid="select-scan-type">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {Object.keys(t.scanTypes).map((type) => (
                      <SelectItem key={type} value={type} data-testid={`scan-type-option-${type}`}>
                        {t.scanTypes[type]}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="form-group">
                <Label htmlFor="url">{t.urlLabel}</Label>
                <Input
                  id="url"
                  type="text"
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  placeholder={t.placeholders[scanType]}
                  required
                  data-testid="input-url"
                />
              </div>

              <Button
                type="submit"
                disabled={loading}
                className="scan-submit-btn"
                data-testid="scan-submit-btn"
              >
                <Search className="btn-icon" />
                {loading
                  ? language === 'ru'
                    ? 'Проверка...'
                    : 'Scanning...'
                  : t.scanButton}
              </Button>
            </form>
          </Card>

          {result && (
            <Card className="result-card" data-testid="result-card">
              <h2 className="result-title" data-testid="result-title">{t.results}</h2>

              <div className="result-stats">
                <div className="stat-box">
                  <div className="stat-label">{t.trustScore}</div>
                  <div className="stat-value" data-testid="result-trust-score">
                    {result.scan.trust_score}/100
                  </div>
                </div>

                <div className="stat-box">
                  <div className="stat-label">{t.riskLevel}</div>
                  <div className={`stat-value ${getRiskColor(result.scan.risk_level)}`} data-testid="result-risk-level">
                    {t.riskLevels[result.scan.risk_level]}
                  </div>
                </div>
              </div>

              <div className="result-details">
                <h3 className="details-title">{t.details}</h3>
                <ul className="details-list" data-testid="result-explanations">
                  {(language === 'ru' ? result.scan.explanations : result.explanations_en).map(
                    (explanation, index) => (
                      <li key={index} className="detail-item" data-testid={`explanation-${index}`}>
                        {explanation}
                      </li>
                    )
                  )}
                </ul>
              </div>
            </Card>
          )}
        </div>
      </main>
    </div>
  );
};

export default ScanPage;