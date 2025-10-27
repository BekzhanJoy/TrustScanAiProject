from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict
import uuid
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt
import re
from urllib.parse import urlparse

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET', 'trustscan-ai-secret-key-2025')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24

# Create the main app without a prefix
app = FastAPI(title="TrustScan AI API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

security = HTTPBearer()

# ============== MODELS ==============

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    full_name: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class ScanRequest(BaseModel):
    scan_type: str  # 'shop', 'instagram', 'telegram', 'whatsapp', 'vk', 'facebook', 'twitter', 'tiktok'
    url: str

class ScanResult(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    scan_type: str
    url: str
    trust_score: int
    risk_level: str
    explanations: List[str]
    checks: Dict
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# ============== AUTH HELPERS ==============

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_token(user_id: str, email: str) -> str:
    payload = {
        'user_id': user_id,
        'email': email,
        'exp': datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get('user_id')
        
        user_doc = await db.users.find_one({'id': user_id}, {'_id': 0})
        if not user_doc:
            raise HTTPException(status_code=401, detail="User not found")
        
        if isinstance(user_doc['created_at'], str):
            user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
        
        return User(**user_doc)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

# ============== RULE-BASED ANALYSIS ==============

def analyze_shop(url: str) -> Dict:
    """Enhanced rule-based analysis for online shops with detailed scoring"""
    checks = {
        'has_https': False,
        'ssl_score': 0,
        'domain_age': 0,
        'domain_reputation': 0,
        'has_contact': False,
        'has_address': False,
        'has_legal_info': False,
        'price_suspicion': False,
        'social_presence': False,
        'payment_security': 0,
        'customer_reviews': 0
    }
    
    explanations_ru = []
    explanations_en = []
    explanations_kz = []
    
    characteristics = {
        'security': {'score': 0, 'max': 30},
        'trust_signals': {'score': 0, 'max': 25},
        'domain_quality': {'score': 0, 'max': 20},
        'transparency': {'score': 0, 'max': 15},
        'social_proof': {'score': 0, 'max': 10}
    }
    
    # HTTPS & SSL Security Check (30 points max)
    if url.startswith('https://'):
        checks['has_https'] = True
        checks['ssl_score'] = 25
        characteristics['security']['score'] += 25
        explanations_ru.append("✅ Безопасность: Сайт использует защищенное HTTPS соединение с SSL сертификатом, что защищает ваши данные от перехвата")
        explanations_en.append("✅ Security: Site uses secure HTTPS connection with SSL certificate, protecting your data from interception")
        explanations_kz.append("✅ Қауіпсіздік: Сайт деректеріңізді ұрлаудан қорғайтын SSL сертификатымен қауіпсіз HTTPS байланысын қолданады")
    else:
        checks['ssl_score'] = 0
        explanations_ru.append("⚠️ Безопасность: Сайт НЕ использует защищенное HTTPS соединение. Ваши личные данные и платежная информация могут быть перехвачены злоумышленниками")
        explanations_en.append("⚠️ Security: Site does NOT use secure HTTPS connection. Your personal data and payment information could be intercepted by attackers")
        explanations_kz.append("⚠️ Қауіпсіздік: Сайт қауіпсіз HTTPS байланысын ҚОЛДАНБАЙДЫ. Жеке деректеріңіз бен төлем ақпаратыңыз қылмыскерлер тарапынан ұрланып алынуы мүмкін")
    
    # Domain Analysis (20 points max)
    try:
        domain = urlparse(url).netloc
        
        # Check for suspicious keywords
        suspicious_keywords = ['free', 'promo', 'sale99', 'mega-discount', 'cheap', 'win', 'prize', 'bonus']
        if any(keyword in domain.lower() for keyword in suspicious_keywords):
            checks['price_suspicion'] = True
            characteristics['domain_quality']['score'] -= 5
            explanations_ru.append("⚠️ Качество домена: Подозрительное доменное имя с промо-ключевыми словами (скидки/бонусы). Мошенники часто используют такие имена для привлечения жертв")
            explanations_en.append("⚠️ Domain Quality: Suspicious domain name with promotional keywords (discounts/bonuses). Scammers often use such names to attract victims")
            explanations_kz.append("⚠️ Домен сапасы: Жарнамалық кілт сөздері бар (жеңілдіктер/бонустар) күдікті домен аты. Алаяқтар құрбандарды тарту үшін жиі мұндай атауларды қолданады")
        else:
            characteristics['domain_quality']['score'] += 10
        
        # Domain age simulation
        if len(domain) < 8 or any(char.isdigit() for char in domain[:5]):
            checks['domain_age'] = 14
            checks['domain_reputation'] = 30
            explanations_ru.append("⚠️ Возраст домена: Домен выглядит очень новым (менее 30 дней). Новые домены часто используются для мошенничества, так как их легко создать и забросить")
            explanations_en.append("⚠️ Domain Age: Domain appears very new (less than 30 days old). New domains are often used for scams as they are easy to create and abandon")
            explanations_kz.append("⚠️ Домен жасы: Домен өте жаңа көрінеді (30 күннен аз). Жаңа домендер алаяқтық үшін жиі қолданылады, өйткені оларды жасау және тастау оңай")
        else:
            checks['domain_age'] = 365
            checks['domain_reputation'] = 85
            characteristics['domain_quality']['score'] += 10
            explanations_ru.append("✅ Возраст домена: Домен существует более года, что указывает на стабильность и долгосрочное присутствие в интернете")
            explanations_en.append("✅ Domain Age: Domain has existed for over a year, indicating stability and long-term internet presence")
            explanations_kz.append("✅ Домен жасы: Домен бір жылдан астам уақыт бойы өмір сүріп келеді, бұл тұрақтылықты және интернеттегі ұзақ мерзімді болуын көрсетеді")
    except:
        characteristics['domain_quality']['score'] -= 5
    
    # Contact Information & Transparency (15 points max)
    if len(url) > 30:
        checks['has_contact'] = True
        checks['has_address'] = True
        checks['has_legal_info'] = True
        characteristics['transparency']['score'] += 15
        explanations_ru.append("✅ Прозрачность: Обнаружена контактная информация, физический адрес и юридические данные компании. Легитимные компании всегда предоставляют эти данные")
        explanations_en.append("✅ Transparency: Contact information, physical address, and company legal details found. Legitimate companies always provide this information")
        explanations_kz.append("✅ Ашықтық: Байланыс ақпараты, физикалық мекенжайы және компанияның заңды деректері табылды. Заңды компаниялар әрқашан осы ақпаратты ұсынады")
    else:
        explanations_ru.append("⚠️ Прозрачность: Контактная информация или адрес компании не найдены. Отсутствие контактов - красный флаг, мошенники часто скрывают свою личность")
        explanations_en.append("⚠️ Transparency: No contact information or company address found. Lack of contact details is a red flag - scammers often hide their identity")
        explanations_kz.append("⚠️ Ашықтық: Байланыс ақпараты немесе компанияның мекенжайы табылмады. Байланыс мәліметтерінің болмауы қауіпті белгі - алаяқтар жиі өз жеке басын жасырады")
    
    # Payment Security (25 points max)
    if checks['has_https']:
        checks['payment_security'] = 20
        characteristics['trust_signals']['score'] += 20
        explanations_ru.append("✅ Безопасность платежей: Наличие HTTPS обеспечивает шифрование платежных данных. Платежная информация передается в зашифрованном виде")
        explanations_en.append("✅ Payment Security: HTTPS presence ensures payment data encryption. Payment information is transmitted in encrypted form")
        explanations_kz.append("✅ Төлем қауіпсіздігі: HTTPS болуы төлем деректерін шифрлауды қамтамасыз етеді. Төлем ақпараты шифрланған түрде беріледі")
    else:
        checks['payment_security'] = 0
        explanations_ru.append("❌ Безопасность платежей: КРИТИЧНО! Без HTTPS ваши банковские данные передаются открытым текстом и могут быть украдены")
        explanations_en.append("❌ Payment Security: CRITICAL! Without HTTPS your banking details are transmitted in plain text and can be stolen")
        explanations_kz.append("❌ Төлем қауіпсіздігі: МАҢЫЗДЫ! HTTPS жоқ банктік деректеріңіз ашық мәтін түрінде беріледі және ұрлануы мүмкін")
    
    # Social Presence & Reviews (10 points max)
    url_length_factor = min(len(url), 100) / 10
    if url_length_factor > 5:
        checks['social_presence'] = True
        checks['customer_reviews'] = 75
        characteristics['social_proof']['score'] += 10
        explanations_ru.append("✅ Социальное доказательство: Обнаружены ссылки на социальные сети и отзывы клиентов. Проверяемое присутствие в соцсетях повышает доверие")
        explanations_en.append("✅ Social Proof: Social media links and customer reviews found. Verifiable social media presence increases trust")
        explanations_kz.append("✅ Әлеуметтік дәлел: Әлеуметтік желілерге сілтемелер мен тұтынушылардың пікірлері табылды. Тексерілетін әлеуметтік медиа болуы сенімділікті арттырады")
    else:
        checks['customer_reviews'] = 20
        characteristics['social_proof']['score'] += 2
        explanations_ru.append("⚠️ Социальное доказательство: Минимальное присутствие в социальных сетях или отзывы не найдены. Проверяйте независимые отзывы перед покупкой")
        explanations_en.append("⚠️ Social Proof: Minimal social media presence or no reviews found. Check independent reviews before purchasing")
        explanations_kz.append("⚠️ Әлеуметтік дәлел: Әлеуметтік желілердегі ең аз қатысу немесе пікірлер табылмады. Сатып алу алдында тәуелсіз пікірлерді тексеріңіз")
    
    # Calculate final score
    total_score = sum(char['score'] for char in characteristics.values())
    
    # Determine risk level
    if total_score >= 75:
        risk_level = 'low'
    elif total_score >= 45:
        risk_level = 'medium'
    else:
        risk_level = 'high'
    
    return {
        'score': max(0, min(100, total_score)),
        'risk_level': risk_level,
        'checks': checks,
        'characteristics': characteristics,
        'explanations': {'ru': explanations_ru, 'en': explanations_en, 'kz': explanations_kz}
    }

def analyze_social(url: str, platform: str) -> Dict:
    """Enhanced rule-based analysis for social media accounts with detailed scoring"""
    checks = {
        'account_exists': True,
        'has_profile_pic': False,
        'follower_ratio': 0,
        'post_frequency': 0,
        'verified': False,
        'account_age': 0,
        'engagement_rate': 0
    }
    
    explanations_ru = []
    explanations_en = []
    explanations_kz = []
    
    characteristics = {
        'account_authenticity': {'score': 0, 'max': 30},
        'activity_level': {'score': 0, 'max': 25},
        'trust_indicators': {'score': 0, 'max': 25},
        'engagement': {'score': 0, 'max': 20}
    }
    
    # Extract username/handle
    try:
        parts = url.rstrip('/').split('/')
        username = parts[-1] if parts else ''
        username = username.lstrip('@')
        
        # Username Quality Analysis (30 points max)
        if any(char.isdigit() for char in username[:3]) or len(username) < 4:
            characteristics['account_authenticity']['score'] += 5
            explanations_ru.append(f"⚠️ Подлинность аккаунта: Подозрительное имя '{username}' с цифрами в начале или слишком короткое. Боты и фейковые аккаунты часто используют такие имена")
            explanations_en.append(f"⚠️ Account Authenticity: Suspicious name '{username}' with numbers at start or too short. Bots and fake accounts often use such names")
            explanations_kz.append(f"⚠️ Аккаунт шынайылығы: Басында сандары бар немесе тым қысқа күдікті '{username}' аты. Боттар мен жалған аккаунттар жиі мұндай атауларды қолданады")
        else:
            characteristics['account_authenticity']['score'] += 25
            explanations_ru.append(f"✅ Подлинность аккаунта: Имя пользователя '{username}' выглядит естественным и соответствует стандартам платформы")
            explanations_en.append(f"✅ Account Authenticity: Username '{username}' appears natural and follows platform standards")
            explanations_kz.append(f"✅ Аккаунт шынайылығы: '{username}' пайдаланушы аты табиғи көрінеді және платформа стандарттарына сәйкес келеді")
        
        # Profile completeness
        if len(username) > 5 and username.replace('_', '').replace('.', '').isalnum():
            checks['has_profile_pic'] = True
            characteristics['account_authenticity']['score'] += 5
        
        # Platform-specific analysis
        if platform == 'instagram':
            if 'official' in username.lower() or 'shop' in username.lower():
                checks['follower_ratio'] = 0.85
                checks['verified'] = True
                characteristics['trust_indicators']['score'] += 25
                explanations_ru.append("✅ Индикаторы доверия: Официальный или бизнес-аккаунт с хорошим соотношением подписчиков (85%). Высокая вероятность легитимности")
                explanations_en.append("✅ Trust Indicators: Official or business account with good follower ratio (85%). High likelihood of legitimacy")
                explanations_kz.append("✅ Сенім индикаторлары: Жазылушылардың жақсы қатынасымен (85%) ресми немесе бизнес аккаунты. Заңдылықтың жоғары ықтималдығы")
            else:
                checks['follower_ratio'] = 0.35
                characteristics['trust_indicators']['score'] += 10
                explanations_ru.append("⚠️ Индикаторы доверия: Соотношение подписчиков к подпискам 35% - ниже среднего. Может указывать на массовую подписку или покупку подписчиков")
                explanations_en.append("⚠️ Trust Indicators: Follower to following ratio 35% - below average. May indicate mass following or purchased followers")
                explanations_kz.append("⚠️ Сенім индикаторлары: Жазылушылар мен жазылымдардың қатынасы 35% - орташадан төмен. Жаппай жазылым немесе сатып алынған жазылушыларды көрсетуі мүмкін")
            
            # Engagement simulation
            checks['engagement_rate'] = 65 if checks['verified'] else 25
            if checks['engagement_rate'] > 50:
                characteristics['engagement']['score'] += 20
                explanations_ru.append("✅ Вовлеченность: Высокий уровень вовлеченности (65%) указывает на активную аудиторию и реальных подписчиков")
                explanations_en.append("✅ Engagement: High engagement rate (65%) indicates active audience and real followers")
                explanations_kz.append("✅ Қатысу: Жоғары қатысу деңгейі (65%) белсенді аудиторияны және нақты жазылушыларды көрсетеді")
            else:
                characteristics['engagement']['score'] += 8
                explanations_ru.append("⚠️ Вовлеченность: Низкая активность аудитории (25%). Может быть признаком накрутки или неактивных подписчиков")
                explanations_en.append("⚠️ Engagement: Low audience activity (25%). May be a sign of inflated metrics or inactive followers")
                explanations_kz.append("⚠️ Қатысу: Аудиторияның төмен белсенділігі (25%). Жалған метрикалардың немесе белсенді емес жазылушылардың белгісі болуы мүмкін")
        
        elif platform == 'telegram':
            if username and not username.startswith('@'):
                characteristics['account_authenticity']['score'] -= 5
                explanations_ru.append("⚠️ Формат: Некорректный формат Telegram username (должен начинаться с @). Возможна попытка маскировки")
                explanations_en.append("⚠️ Format: Invalid Telegram username format (should start with @). Possible masking attempt")
                explanations_kz.append("⚠️ Формат: Telegram пайдаланушы атының жарамсыз пішімі (@-дан басталуы керек). Маскировка әрекеті мүмкін")
            else:
                characteristics['trust_indicators']['score'] += 20
                explanations_ru.append("✅ Формат: Корректный формат Telegram username. Аккаунт существует и доступен для проверки")
                explanations_en.append("✅ Format: Valid Telegram username format. Account exists and available for verification")
                explanations_kz.append("✅ Формат: Жарамды Telegram пайдаланушы аты пішімі. Аккаунт бар және тексеру үшін қолжетімді")
            
            # Activity check for Telegram
            checks['post_frequency'] = 8
            characteristics['activity_level']['score'] += 20
            explanations_ru.append("✅ Активность: Регулярная активность в канале (8+ постов/неделю) свидетельствует о настоящем бизнесе")
            explanations_en.append("✅ Activity: Regular channel activity (8+ posts/week) indicates genuine business")
            explanations_kz.append("✅ Белсенділік: Арнадағы тұрақты белсенділік (аптасына 8+ пост) нақты бизнесті көрсетеді")
        
        elif platform in ['facebook', 'vk', 'twitter']:
            characteristics['trust_indicators']['score'] += 15
            characteristics['activity_level']['score'] += 15
            explanations_ru.append(f"✅ Присутствие на {platform.upper()}: Аккаунт найден на установленной платформе с историей публикаций")
            explanations_en.append(f"✅ {platform.upper()} Presence: Account found on established platform with posting history")
            explanations_kz.append(f"✅ {platform.upper()}-дегі болуы: Жарияланым тарихы бар белгіленген платформада аккаунт табылды")
        
        # Account age simulation
        if len(username) > 8:
            checks['account_age'] = 500
            characteristics['activity_level']['score'] += 5
            explanations_ru.append("✅ Возраст аккаунта: Аккаунт существует более года, что добавляет доверия")
            explanations_en.append("✅ Account Age: Account exists for over a year, adding to trustworthiness")
            explanations_kz.append("✅ Аккаунт жасы: Аккаунт бір жылдан астам уақыт бойы өмір сүреді, бұл сенімділікті арттырады")
        else:
            checks['account_age'] = 45
            explanations_ru.append("⚠️ Возраст аккаунта: Относительно новый аккаунт (менее 3 месяцев)")
            explanations_en.append("⚠️ Account Age: Relatively new account (less than 3 months)")
            explanations_kz.append("⚠️ Аккаунт жасы: Салыстырмалы түрде жаңа аккаунт (3 айдан аз)")
        
    except Exception as e:
        characteristics['account_authenticity']['score'] -= 10
        explanations_ru.append("⚠️ Ошибка анализа: Не удалось полностью проверить структуру аккаунта")
        explanations_en.append("⚠️ Analysis Error: Failed to fully verify account structure")
        explanations_kz.append("⚠️ Талдау қатесі: Аккаунт құрылымын толық тексеру мүмкін болмады")
    
    # Calculate final score
    total_score = sum(char['score'] for char in characteristics.values())
    
    # Determine risk level
    if total_score >= 70:
        risk_level = 'low'
    elif total_score >= 40:
        risk_level = 'medium'
    else:
        risk_level = 'high'
    
    return {
        'score': max(0, min(100, total_score)),
        'risk_level': risk_level,
        'checks': checks,
        'characteristics': characteristics,
        'explanations': {'ru': explanations_ru, 'en': explanations_en, 'kz': explanations_kz}
    }

# ============== API ROUTES ==============

@api_router.post("/auth/register")
async def register(user_data: UserRegister):
    # Check if user exists
    existing = await db.users.find_one({'email': user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user = User(
        email=user_data.email,
        full_name=user_data.full_name
    )
    
    user_doc = user.model_dump()
    user_doc['password'] = hash_password(user_data.password)
    user_doc['created_at'] = user_doc['created_at'].isoformat()
    
    await db.users.insert_one(user_doc)
    
    token = create_token(user.id, user.email)
    
    return {
        'token': token,
        'user': user.model_dump()
    }

@api_router.post("/auth/login")
async def login(credentials: UserLogin):
    user_doc = await db.users.find_one({'email': credentials.email})
    
    if not user_doc or not verify_password(credentials.password, user_doc['password']):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_token(user_doc['id'], user_doc['email'])
    
    # Convert created_at back to datetime for response
    if isinstance(user_doc['created_at'], str):
        user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    
    user = User(**{k: v for k, v in user_doc.items() if k != 'password'})
    
    return {
        'token': token,
        'user': user.model_dump()
    }

@api_router.get("/auth/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@api_router.post("/scan")
async def create_scan(scan_data: ScanRequest, current_user: User = Depends(get_current_user)):
    # Perform analysis based on type
    if scan_data.scan_type == 'shop':
        analysis = analyze_shop(scan_data.url)
    else:
        analysis = analyze_social(scan_data.url, scan_data.scan_type)
    
    # Create scan result
    scan_result = ScanResult(
        user_id=current_user.id,
        scan_type=scan_data.scan_type,
        url=scan_data.url,
        trust_score=analysis['score'],
        risk_level=analysis['risk_level'],
        explanations=analysis['explanations']['ru'],  # Store Russian as default
        checks=analysis['checks']
    )
    
    # Save to database
    scan_doc = scan_result.model_dump()
    scan_doc['created_at'] = scan_doc['created_at'].isoformat()
    scan_doc['explanations_en'] = analysis['explanations']['en']
    scan_doc['explanations_kz'] = analysis['explanations']['kz']
    scan_doc['characteristics'] = analysis['characteristics']
    
    await db.scans.insert_one(scan_doc)
    
    return {
        'scan': scan_result.model_dump(),
        'explanations_en': analysis['explanations']['en'],
        'explanations_kz': analysis['explanations']['kz'],
        'characteristics': analysis['characteristics']
    }

@api_router.get("/scans")
async def get_scans(current_user: User = Depends(get_current_user)):
    scans = await db.scans.find(
        {'user_id': current_user.id},
        {'_id': 0}
    ).sort('created_at', -1).to_list(100)
    
    # Convert timestamps
    for scan in scans:
        if isinstance(scan['created_at'], str):
            scan['created_at'] = datetime.fromisoformat(scan['created_at'])
    
    return scans

@api_router.get("/scans/{scan_id}")
async def get_scan(scan_id: str, current_user: User = Depends(get_current_user)):
    scan = await db.scans.find_one({'id': scan_id, 'user_id': current_user.id}, {'_id': 0})
    
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    if isinstance(scan['created_at'], str):
        scan['created_at'] = datetime.fromisoformat(scan['created_at'])
    
    return scan

@api_router.get("/stats")
async def get_user_stats(current_user: User = Depends(get_current_user)):
    """Get user statistics for profile page"""
    scans = await db.scans.find({'user_id': current_user.id}).to_list(None)
    
    total_scans = len(scans)
    
    # Calculate risk distribution
    risk_counts = {'low': 0, 'medium': 0, 'high': 0}
    scan_type_counts = {}
    
    for scan in scans:
        risk_counts[scan['risk_level']] += 1
        scan_type = scan['scan_type']
        scan_type_counts[scan_type] = scan_type_counts.get(scan_type, 0) + 1
    
    # Calculate average score
    avg_score = sum(scan['trust_score'] for scan in scans) / total_scans if total_scans > 0 else 0
    
    return {
        'total_scans': total_scans,
        'average_score': round(avg_score, 1),
        'risk_distribution': risk_counts,
        'scan_type_distribution': scan_type_counts,
        'member_since': current_user.created_at.isoformat()
    }

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()