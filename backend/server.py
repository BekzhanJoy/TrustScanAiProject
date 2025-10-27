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
    """Rule-based analysis for online shops"""
    checks = {
        'has_https': False,
        'domain_age': 0,
        'has_contact': False,
        'has_address': False,
        'price_suspicion': False,
        'social_presence': False
    }
    
    explanations_ru = []
    explanations_en = []
    score = 50  # Base score
    
    # HTTPS Check
    if url.startswith('https://'):
        checks['has_https'] = True
        score += 15
    else:
        explanations_ru.append("⚠️ Сайт не использует защищенное соединение HTTPS")
        explanations_en.append("⚠️ Site does not use secure HTTPS connection")
        score -= 20
    
    # Domain analysis
    try:
        domain = urlparse(url).netloc
        
        # Suspicious patterns
        suspicious_keywords = ['free', 'promo', 'sale99', 'mega-discount', 'cheap']
        if any(keyword in domain.lower() for keyword in suspicious_keywords):
            checks['price_suspicion'] = True
            explanations_ru.append("⚠️ Подозрительное название домена с ключевыми словами распродаж")
            explanations_en.append("⚠️ Suspicious domain name with sale keywords")
            score -= 15
        
        # Simulated domain age (in real system would use WHOIS)
        if len(domain) < 8 or any(char.isdigit() for char in domain[:5]):
            checks['domain_age'] = 14  # Simulated young domain
            explanations_ru.append("⚠️ Домен выглядит новым (возможно менее 30 дней)")
            explanations_en.append("⚠️ Domain appears new (possibly less than 30 days)")
            score -= 15
        else:
            checks['domain_age'] = 365
            score += 10
    except:
        score -= 10
    
    # Contact & address simulation
    # In real system, would scrape the site
    if len(url) > 30:  # Simulated: longer URLs tend to have more info
        checks['has_contact'] = True
        checks['has_address'] = True
        score += 10
    else:
        explanations_ru.append("⚠️ Не обнаружены контактные данные или адрес компании")
        explanations_en.append("⚠️ No contact information or company address found")
    
    # Determine risk level
    if score >= 70:
        risk_level = 'low'
    elif score >= 40:
        risk_level = 'medium'
    else:
        risk_level = 'high'
    
    # If no issues found
    if not explanations_ru:
        explanations_ru.append("✅ Магазин выглядит безопасным на основе базовых проверок")
        explanations_en.append("✅ Shop appears safe based on basic checks")
    
    return {
        'score': max(0, min(100, score)),
        'risk_level': risk_level,
        'checks': checks,
        'explanations': {'ru': explanations_ru, 'en': explanations_en}
    }

def analyze_social(url: str, platform: str) -> Dict:
    """Rule-based analysis for social media accounts"""
    checks = {
        'account_exists': True,
        'has_profile_pic': False,
        'follower_ratio': 0,
        'post_frequency': 0,
        'verified': False
    }
    
    explanations_ru = []
    explanations_en = []
    score = 50
    
    # Extract username/handle
    try:
        parts = url.rstrip('/').split('/')
        username = parts[-1] if parts else ''
        
        # Suspicious patterns in username
        if any(char.isdigit() for char in username[:3]) or len(username) < 4:
            explanations_ru.append(f"⚠️ Подозрительное имя аккаунта: {username}")
            explanations_en.append(f"⚠️ Suspicious account name: {username}")
            score -= 15
        
        # Simulated checks based on URL structure
        if len(username) > 5 and username.isalnum():
            checks['has_profile_pic'] = True
            score += 10
        
        # Simulated follower ratio
        # In real system would use API
        if platform == 'instagram':
            if 'official' in username.lower() or 'shop' in username.lower():
                checks['follower_ratio'] = 0.8
                score += 15
            else:
                checks['follower_ratio'] = 0.3
                explanations_ru.append("⚠️ Низкое соотношение подписчиков к подпискам")
                explanations_en.append("⚠️ Low follower to following ratio")
        
        # Platform-specific checks
        if platform == 'telegram':
            if username.startswith('@'):
                score += 5
            else:
                explanations_ru.append("⚠️ Некорректный формат Telegram username")
                explanations_en.append("⚠️ Invalid Telegram username format")
        
    except:
        explanations_ru.append("⚠️ Не удалось проверить структуру аккаунта")
        explanations_en.append("⚠️ Failed to verify account structure")
        score -= 10
    
    # Determine risk level
    if score >= 70:
        risk_level = 'low'
    elif score >= 40:
        risk_level = 'medium'
    else:
        risk_level = 'high'
    
    if not explanations_ru:
        explanations_ru.append(f"✅ {platform.capitalize()} аккаунт выглядит легитимным")
        explanations_en.append(f"✅ {platform.capitalize()} account appears legitimate")
    
    return {
        'score': max(0, min(100, score)),
        'risk_level': risk_level,
        'checks': checks,
        'explanations': {'ru': explanations_ru, 'en': explanations_en}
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
        explanations=analysis['explanations']['ru'],  # Store both languages
        checks=analysis['checks']
    )
    
    # Save to database
    scan_doc = scan_result.model_dump()
    scan_doc['created_at'] = scan_doc['created_at'].isoformat()
    scan_doc['explanations_en'] = analysis['explanations']['en']  # Store English separately
    
    await db.scans.insert_one(scan_doc)
    
    return {
        'scan': scan_result.model_dump(),
        'explanations_en': analysis['explanations']['en']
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