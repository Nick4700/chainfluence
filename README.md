# Chainfluence - Blockchain Tabanlı Influencer Platformu

Reklamverenler ve influencerların buluştuğu, Stellar blockchain ve Soroban smart contract teknolojisi ile güçlendirilmiş merkezi olmayan bir platform. Reklam teklifleri oluşturun, başvurular yapın ve güvenli bir şekilde işbirliği fırsatları yakalayın.

## 🚀 Özellikler

### Platform Özellikleri
- **Kullanıcı Yönetimi**: Güvenli kullanıcı giriş/kayıt sistemi
- **Rol Bazlı Erişim**: Admin, Reklamveren ve Influencer rolleri
- **Reklam Teklifleri**: Reklamverenler detaylı reklam teklifleri oluşturabilir
- **Başvuru Sistemi**: Influencerlar tekliflere başvuru yapabilir
- **Onay Mekanizması**: Çok aşamalı onay sistemi (Reklamveren → Admin)
- **Profil Yönetimi**: Sosyal medya linkleri ve biyografi yönetimi
- **İş Takibi**: Başvuru durumlarını ve tamamlanan işleri takip edin

### Blockchain Entegrasyonu
- **Soroban Smart Contract**: Stellar blockchain üzerinde çalışan akıllı kontrat
- **Güvenli Ödemeler**: Token tabanlı ödeme sistemi
- **Şeffaflık**: Tüm işlemler blockchain üzerinde kayıt altında
- **Freighter Wallet Entegrasyonu**: Stellar cüzdan bağlantısı

## 📋 Gereksinimler

### Backend
- Python 3.8+
- MySQL 5.7+ veya MariaDB 10.3+
- pip (Python paket yöneticisi)

### Blockchain
- Stellar Testnet hesabı
- Freighter Wallet (tarayıcı eklentisi)
- Soroban RPC erişimi

## 🔧 Kurulum

### 1. Projeyi İndirin

```bash
git clone <repository-url>
cd hackaton_finalversion
```

### 2. Python Bağımlılıklarını Yükleyin

```bash
pip install -r requirements.txt
```

### 3. Veritabanı Kurulumu

MySQL veritabanını oluşturun:

```sql
CREATE DATABASE infu2 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. Yapılandırma

`config.py` dosyasında veritabanı bağlantı bilgilerinizi güncelleyin:

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://kullanici_adi:sifre@localhost:3306/infu2'
```

**ÖNEMLİ**: Üretim ortamında `SECRET_KEY` değerini mutlaka değiştirin!

### 5. Uygulamayı Başlatın

```bash
python app.py
```

Uygulama `http://localhost:5000` adresinde çalışacaktır.

## 🔗 Blockchain Yapılandırması

### Soroban Smart Contract Bilgileri

- **Contract ID**: `CCZCW2RJFULZZ4OUKNLM54H36QK2LCTD2ARL4F2L4GCPX3WG6JNBPTM7`
- **Network**: Test SDF Network ; September 2015 (Stellar Testnet)
- **Contract Adresi**: `hackaton/soroban-hello-world/contracts/hello-world/`

### Contract Fonksiyonları

Smart contract aşağıdaki fonksiyonları içerir:

- `initialize(admin: Address)`: Kontratı admin adresi ile başlatır
- `create_campaign(advertiser: Address, token: Address, amount: i128) -> u64`: Yeni kampanya oluşturur
- `assign_influencer(campaign_id: u64, influencer: Address)`: Influencer atar ve fonları kilitler
- `submit_work(campaign_id: u64)`: İş teslimi yapar
- `approve_work(campaign_id: u64)`: İşi onaylar ve ödemeyi yapar
- `cancel_campaign(campaign_id: u64)`: Kampanyayı iptal eder

### Frontend API Kullanımı

Blockchain işlemleri için `hackaton/soroban-hello-world/soroban-api/` dizinindeki JavaScript API kullanılır:

```javascript
import { connectWallet, callContract } from './soroban-api/src/index.js';

// Cüzdan bağlantısı
const wallet = await connectWallet();

// Contract çağrısı
const result = await callContract('create_campaign', args, wallet.publicKey);
```

## 👤 Varsayılan Admin Hesabı

İlk çalıştırmada otomatik olarak oluşturulur:

- **Kullanıcı Adı**: `admin`
- **Şifre**: `admin123`
- **E-posta**: `admin@example.com`

**⚠️ ÖNEMLİ**: Üretim ortamında mutlaka şifreyi değiştirin!

## 📖 Kullanım Kılavuzu

### Reklamveren Olarak

1. Kayıt olurken "Reklamveren" rolünü seçin (veya mevcut hesabınızla giriş yapın)
2. Reklamveren panelinden yeni reklam teklifi oluşturun
3. İsteğe bağlı olarak blockchain kampanya ID'si ekleyin
4. Influencer başvurularını inceleyin ve onaylayın/reddedin
5. Onaylanan başvurular admin onayına gönderilir

### Influencer Olarak

1. Kayıt olurken "Influencer" rolünü seçin (veya mevcut hesabınızla giriş yapın)
2. Aktif reklam tekliflerini görüntüleyin
3. İlgilendiğiniz tekliflere başvuru yapın (Stellar wallet adresinizi ekleyin)
4. Başvuru durumunuzu takip edin
5. Onaylanan işleri tamamladıktan sonra teslim edin

### Admin Olarak

1. Admin panelinden reklamveren onaylı başvuruları görüntüleyin
2. Anlaşmaları onaylayın veya reddedin
3. Tamamlanan işleri kontrol edin ve final onayı verin
4. Gerekirse anlaşmaları iptal edin
5. Sistem genelinde kontrol sağlayın

## 🗄️ Veritabanı Yapısı

### Tablolar

- **users**: Kullanıcı bilgileri ve rolleri
- **profiles**: Kullanıcı profilleri (sosyal medya linkleri, biyografi)
- **ad_offers**: Reklam teklifleri (blockchain_campaign_id ile blockchain entegrasyonu)
- **applications**: Influencer başvuruları (stellar_address ile wallet entegrasyonu)
- **agreements**: Admin onaylı anlaşmalar ve iş tamamlama durumları

### İlişkiler

```
users (1) ── (1) profiles
users (1) ── (N) ad_offers
users (1) ── (N) applications
ad_offers (1) ── (N) applications
applications (1) ── (1) agreements
```

## 🛠️ Teknolojiler

### Backend
- **Flask 2.3.3**: Web framework
- **SQLAlchemy 3.0.5**: ORM (Object-Relational Mapping)
- **MySQL**: Veritabanı
- **Flask-Login 0.6.3**: Kimlik doğrulama
- **Flask-WTF 1.2.1**: Form yönetimi ve CSRF koruması
- **PyMySQL 1.1.0**: MySQL bağlantı sürücüsü

### Frontend
- **Bootstrap 5**: Responsive UI framework
- **JavaScript (ES6+)**: İstemci tarafı mantık
- **Freighter API**: Stellar wallet entegrasyonu

### Blockchain
- **Stellar SDK**: Blockchain işlemleri
- **Soroban**: Smart contract platformu
- **Freighter**: Cüzdan entegrasyonu

## 🔐 Güvenlik Notları

### Üretim Ortamı İçin

1. **SECRET_KEY**: `config.py` dosyasında güçlü bir secret key kullanın
2. **Veritabanı Şifreleri**: Güvenli şifreler kullanın ve ortam değişkenlerinde saklayın
3. **Admin Şifresi**: İlk kurulumdan sonra mutlaka değiştirin
4. **HTTPS**: Üretim ortamında mutlaka HTTPS kullanın
5. **CORS**: Gerekirse CORS ayarlarını yapılandırın
6. **Rate Limiting**: API endpoint'lerine rate limiting ekleyin

### Blockchain Güvenliği

- Testnet kullanıyorsanız gerçek fon kullanmayın
- Private key'leri asla paylaşmayın
- Contract çağrılarını simüle edin ve test edin
- Transaction fee'leri kontrol edin

## 📁 Proje Yapısı

```
hackaton_finalversion/
├── app.py                 # Ana Flask uygulaması
├── config.py              # Yapılandırma dosyası
├── models.py              # Veritabanı modelleri
├── forms.py               # WTForms form sınıfları
├── requirements.txt       # Python bağımlılıkları
├── static/                # Statik dosyalar (CSS, JS, images)
│   ├── css/
│   ├── js/
│   └── images/
├── templates/             # Jinja2 şablonları
│   ├── admin/
│   ├── advertiser/
│   ├── influencer/
│   └── ...
└── hackaton/
    └── soroban-hello-world/  # Soroban smart contract
        ├── contracts/
        │   └── hello-world/
        └── soroban-api/      # JavaScript API
```

## 🧪 Test

### Veritabanı Testi

```bash
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database created successfully!')"
```

### Blockchain Testi

Soroban contract testleri için:

```bash
cd hackaton/soroban-hello-world
cargo test
```

## 🐛 Bilinen Sorunlar

- Testnet üzerinde çalışmaktadır (mainnet için contract yeniden deploy edilmelidir)
- Freighter wallet kurulumu gereklidir
- MySQL bağlantı ayarları manuel yapılandırılmalıdır

## 📝 Lisans

Bu proje eğitim ve hackathon amaçlıdır.

## 🤝 Katkıda Bulunma

1. Fork edin
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit edin (`git commit -m 'Add some amazing feature'`)
4. Push edin (`git push origin feature/amazing-feature`)
5. Pull Request açın

## 📞 İletişim

Sorularınız için issue açabilirsiniz.

---

**Not**: Bu platform Stellar Testnet üzerinde çalışmaktadır. Mainnet'e geçiş için contract yeniden deploy edilmelidir.


// Admin phraseleri TEST amaçlı admin hesabı

birth conduct pipe ozone neglect wagon genuine duck tray goddess burden dust similar horror fault muffin endless olympic ready merge figure grain curtain service
