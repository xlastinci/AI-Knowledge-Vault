# AI Knowledge Vault

## 🧠 Proje Özeti

AI Knowledge Vault, kullanıcıların kendi belgelerini (PDF, DOCX, TXT) yükleyerek yapay zekâ ile analiz ettirdiği, soru sorarak anında yanıt alabileceği kişisel bilgi asistanı platformudur. Sistem tamamen otomatik çalışır, vektör veritabanı ile semantik arama yapar ve GPT-4o-mini ile akıllı yanıtlar üretir.

## 🎯 Ana Özellikler

- ✅ **Kullanıcı Yönetimi**: JWT tabanlı güvenli kimlik doğrulama
- ✅ **Belge Yönetimi**: PDF, DOCX ve TXT dosya yükleme ve işleme
- ✅ **AI Sorgu Sistemi**: Doğal dilde soru sorma ve akıllı yanıt alma
- ✅ **Vektör Arama**: ChromaDB ile semantik benzerlik araması
- ✅ **Lokal Embedding**: Sentence-Transformers ile ücretsiz embedding
- ✅ **Kullanıcı İstatistikleri**: Belge sayısı, sorgu sayısı ve depolama takibi
- ✅ **Responsive UI**: Modern, temiz ve kullanıcı dostu arayüz

## 🏗️ Teknoloji Altyapısı

### Backend
- **Framework**: FastAPI (Python 3.11)
- **Veritabanı**: MongoDB (kullanıcı, belge ve sorgu verileri)
- **Vektör DB**: ChromaDB (embedding ve semantik arama)
- **Embedding**: Sentence-Transformers (all-MiniLM-L6-v2) - Lokal ve ücretsiz
- **LLM**: GPT-4o-mini (Emergent LLM Key ile)
- **Kimlik Doğrulama**: JWT + bcrypt
- **Dosya İşleme**: PyPDF2, python-docx

### Frontend
- **Framework**: React 19
- **UI Kütüphanesi**: Shadcn/UI + Radix UI
- **Styling**: TailwindCSS
- **Routing**: React Router
- **HTTP Client**: Axios
- **Notifications**: Sonner

## 📁 Proje Yapısı

```
/app/
├── backend/
│   ├── server.py              # Ana FastAPI uygulaması
│   ├── .env                   # Ortam değişkenleri
│   ├── requirements.txt       # Python bağımlılıkları
│   └── chroma_db/            # ChromaDB vektör veritabanı
├── frontend/
│   ├── src/
│   │   ├── App.js            # Ana React bileşeni
│   │   ├── App.css           # Global stiller
│   │   ├── pages/
│   │   │   ├── LandingPage.jsx    # Giriş sayfası
│   │   │   └── Dashboard.jsx      # Kullanıcı dashboard'u
│   │   └── components/ui/    # Shadcn UI bileşenleri
│   ├── package.json          # Node.js bağımlılıkları
│   └── .env                  # Frontend ortam değişkenleri
└── README.md
```

## 🚀 Kurulum ve Çalıştırma

### Gereksinimler
- Python 3.11+
- Node.js 18+
- MongoDB
- Git

### 1. Depoyu Klonlayın
```bash
git clone <repository-url>
cd ai-knowledge-vault
```

### 2. Backend Kurulumu
```bash
cd backend

# Sanal ortam oluşturun
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Bağımlılıkları yükleyin
pip install -r requirements.txt

# .env dosyasını yapılandırın (örnek aşağıda)
# Backend'i başlatın
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### 3. Frontend Kurulumu
```bash
cd frontend

# Bağımlılıkları yükleyin
yarn install

# .env dosyasını yapılandırın
# Frontend'i başlatın
yarn start
```

## ⚙️ Ortam Değişkenleri

### Backend (.env)
```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="ai_knowledge_vault"
CORS_ORIGINS="*"
EMERGENT_LLM_KEY=sk-emergent-9B4CeFc8b1aC33497D
JWT_SECRET=your-secret-key-change-in-production
CHROMA_PERSIST_DIR="/app/backend/chroma_db"
```

### Frontend (.env)
```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

## 🔄 Sistem Akışı

### 1. Kullanıcı Kaydı ve Girişi
- Kullanıcı kayıt olur → MongoDB'de kullanıcı kaydı oluşturulur
- ChromaDB'de kullanıcıya özel koleksiyon oluşturulur
- JWT token üretilir ve döndürülür

### 2. Belge Yükleme
```
Dosya yükleme → Text çıkarma (PDF/DOCX/TXT)
    ↓
Text chunk'lara bölünür (500 karakter)
    ↓
Her chunk Sentence-Transformer ile embed edilir (lokal)
    ↓
Embedding'ler ChromaDB'de saklanır
    ↓
Belge bilgileri MongoDB'de saklanır
```

### 3. AI Sorgu Sistemi
```
Kullanıcı soru sorar
    ↓
Soru embed edilir
    ↓
ChromaDB'de en yakın 5 chunk bulunur (vektör benzerliği)
    ↓
Bulunan chunk'lar context olarak GPT-4o-mini'ye gönderilir
    ↓
AI yanıt üretir
    ↓
Yanıt + kaynak bilgileri kullanıcıya döndürülür
    ↓
Sorgu MongoDB'de saklanır
```

## 🎨 UI/UX Özellikleri

- **Modern Design**: Gradient arka planlar, glassmorphism efektleri
- **Responsive**: Mobil, tablet ve desktop uyumlu
- **Temiz Arayüz**: Minimal ve kullanıcı dostu
- **Smooth Animations**: Geçiş animasyonları ve hover efektleri
- **Color Palette**: Blue-Indigo gradient (profesyonel ve güvenilir görünüm)

## 📊 API Endpoints

### Auth
- `POST /api/auth/register` - Yeni kullanıcı kaydı
- `POST /api/auth/login` - Kullanıcı girişi
- `GET /api/auth/me` - Mevcut kullanıcı bilgileri

### Documents
- `POST /api/documents/upload` - Belge yükleme (multipart/form-data)
- `GET /api/documents` - Kullanıcının belgelerini listele
- `DELETE /api/documents/{document_id}` - Belge silme

### Query
- `POST /api/query` - AI'a soru sorma
- `GET /api/queries` - Sorgu geçmişi

### Stats
- `GET /api/stats` - Kullanıcı istatistikleri

## 🔒 Güvenlik

- JWT tabanlı kimlik doğrulama
- Bcrypt ile şifre hashleme
- CORS politikaları
- Kullanıcı bazlı veri izolasyonu (her kullanıcı kendi verilerine erişebilir)
- Dosya tipi doğrulama
- Token süresi dolma kontrolü

## 📈 Gelir Modeli (Planlanmış - Henüz Entegre Edilmedi)

### Abonelik Paketleri
- **Basic Plan**: $10/ay - 2GB veri, 100 sorgu/ay
- **Pro Plan**: $25/ay - 10GB veri, 500 sorgu/ay
- **Enterprise Plan**: $50/ay - Sınırsız

### Ödeme Entegrasyonu (Gelecek Özellik)
Bu özellikler henüz entegre edilmemiştir. Eklemek için:

#### Stripe Entegrasyonu
1. Stripe hesabı oluşturun: https://dashboard.stripe.com/register
2. API anahtarlarınızı alın (Publishable Key & Secret Key)
3. Backend'e Stripe SDK'sını ekleyin:
```bash
pip install stripe
```

4. Ödeme endpoint'leri ekleyin:
```python
import stripe
stripe.api_key = os.environ.get('STRIPE_SECRET_KEY')

@api_router.post("/create-checkout-session")
async def create_checkout_session(plan: str, current_user: dict = Depends(get_current_user)):
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price': 'price_id_from_stripe',  # Stripe'da oluşturduğunuz fiyat ID'si
            'quantity': 1,
        }],
        mode='subscription',
        success_url='https://yourdomain.com/success',
        cancel_url='https://yourdomain.com/cancel',
        client_reference_id=current_user['id']
    )
    return {'sessionId': session.id}

@api_router.post("/webhook")
async def stripe_webhook(request: Request):
    # Webhook'u işle ve kullanıcının planını güncelle
    pass
```

5. Frontend'de Stripe Checkout'u entegre edin:
```bash
yarn add @stripe/stripe-js
```

#### E-posta Bildirimleri (Gelecek Özellik)

**SendGrid ile:**
1. SendGrid hesabı: https://signup.sendgrid.com/
2. API Key oluşturun
3. Kurulum:
```bash
pip install sendgrid
```

4. E-posta gönderme fonksiyonu:
```python
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

def send_welcome_email(user_email: str, user_name: str):
    message = Mail(
        from_email='noreply@aiknowledgevault.com',
        to_emails=user_email,
        subject='Welcome to AI Knowledge Vault',
        html_content=f'<strong>Hello {user_name}!</strong>'
    )
    sg = SendGridAPIClient(os.environ.get('SENDGRID_API_KEY'))
    sg.send(message)
```

**Mailgun ile:**
1. Mailgun hesabı: https://signup.mailgun.com/
2. Domain doğrulama yapın
3. Kurulum:
```bash
pip install requests
```

4. E-posta gönderme:
```python
import requests

def send_email(to: str, subject: str, text: str):
    return requests.post(
        "https://api.mailgun.net/v3/YOUR_DOMAIN/messages",
        auth=("api", os.environ.get('MAILGUN_API_KEY')),
        data={
            "from": "AI Knowledge Vault <noreply@yourdomain.com>",
            "to": [to],
            "subject": subject,
            "text": text
        }
    )
```

### Kullanım Limitleri Uygulama

Backend'de plan bazlı limitler ekleyin:

```python
@api_router.post("/documents/upload")
async def upload_document(file: UploadFile, current_user: dict = Depends(get_current_user)):
    # Plan limiti kontrolü
    limits = {
        'basic': {'storage': 2 * 1024 * 1024 * 1024, 'queries': 100},  # 2GB
        'pro': {'storage': 10 * 1024 * 1024 * 1024, 'queries': 500},   # 10GB
        'enterprise': {'storage': float('inf'), 'queries': float('inf')}
    }
    
    user_plan = current_user.get('plan', 'basic')
    if current_user.get('storage_used', 0) >= limits[user_plan]['storage']:
        raise HTTPException(status_code=403, detail='Storage limit reached')
    
    # ... devam et
```

## 🧪 Test

### Backend Testi
```bash
# API health check
curl http://localhost:8001/api/

# Kullanıcı kaydı
curl -X POST http://localhost:8001/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Test User","email":"test@example.com","password":"password123"}'
```

### Frontend Testi
```bash
yarn test
```

## 🐛 Yaygın Sorunlar ve Çözümler

### MongoDB Bağlantı Hatası
```
pymongo.errors.ServerSelectionTimeoutError
```
**Çözüm**: MongoDB'nin çalıştığından emin olun:
```bash
sudo systemctl start mongodb
```

### ChromaDB Persist Hatası
```
Error: Cannot persist to directory
```
**Çözüm**: Dizin izinlerini kontrol edin:
```bash
mkdir -p backend/chroma_db
chmod 755 backend/chroma_db
```

### LLM API Hatası
```
Error querying LLM
```
**Çözüm**: EMERGENT_LLM_KEY'in .env dosyasında doğru tanımlandığından emin olun.

### Frontend CORS Hatası
```
Access-Control-Allow-Origin error
```
**Çözüm**: Backend .env'de CORS_ORIGINS ayarını kontrol edin.

## 📝 Gelecek Özellikler

- [ ] Stripe ödeme entegrasyonu
- [ ] E-posta bildirimleri (SendGrid/Mailgun)
- [ ] Otomatik aylık kullanım raporları
- [ ] Ekip/Team özelliği (ortak belgeler)
- [ ] OCR desteği (görsel belgeler)
- [ ] Çoklu dil desteği
- [ ] Excel/CSV desteği
- [ ] Belge etiketleme sistemi
- [ ] Gelişmiş arama filtreleri
- [ ] API erişimi (Enterprise plan)
- [ ] White-label çözümü
- [ ] Bulk belge yükleme
- [ ] Belge versiyonlama

## 🔐 Deployment

### Docker ile Deployment

1. **Dockerfile oluşturun** (backend):
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8001"]
```

2. **Docker Compose**:
```yaml
version: '3.8'
services:
  mongodb:
    image: mongo:latest
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db
  
  backend:
    build: ./backend
    ports:
      - "8001:8001"
    environment:
      - MONGO_URL=mongodb://mongodb:27017
    depends_on:
      - mongodb
  
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - REACT_APP_BACKEND_URL=http://localhost:8001

volumes:
  mongo_data:
```

3. **Çalıştırma**:
```bash
docker-compose up -d
```

### Cloud Deployment (DigitalOcean/Railway/Render)

1. Repository'yi Git'e push edin
2. Platform'da yeni proje oluşturun
3. Environment variables'ları ayarlayın
4. Deploy edin

**Not**: Production'da mutlaka:
- JWT_SECRET'i güçlü bir değerle değiştirin
- CORS_ORIGINS'i domain'inizle sınırlayın
- HTTPS kullanın
- Database backup'ları alın

## 👥 Katkıda Bulunma

1. Fork edin
2. Feature branch oluşturun (`git checkout -b feature/AmazingFeature`)
3. Commit edin (`git commit -m 'Add some AmazingFeature'`)
4. Push edin (`git push origin feature/AmazingFeature`)
5. Pull Request açın

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır.

## 📧 İletişim

Proje Sahibi - AI Knowledge Vault Team

Proje Linki: [https://github.com/yourusername/ai-knowledge-vault](https://github.com/yourusername/ai-knowledge-vault)

---

**Not**: Bu proje MVP (Minimum Viable Product) aşamasındadır. Ödeme ve e-posta entegrasyonları henüz eklenmemiştir. Yukarıdaki "Gelir Modeli" bölümünde detaylı entegrasyon talimatları bulunmaktadır.
