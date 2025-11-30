# Influencer Platform

Reklamverenler ve influencerların buluştuğu bir platform. Reklam teklifleri oluşturun, başvurular yapın ve işbirliği fırsatları yakalayın.

## Özellikler

- **Kullanıcı Yönetimi**: Kullanıcı giriş/kayıt sistemi
- **Rol Bazlı Erişim**: Admin, Reklamveren ve Influencer rolleri
- **Reklam Teklifleri**: Reklamverenler reklam teklifleri oluşturabilir
- **Başvuru Sistemi**: Influencerlar tekliflere başvuru yapabilir
- **Onay Mekanizması**: Reklamveren ve Admin onayı ile anlaşmalar gerçekleşir
- **Profil Yönetimi**: Kullanıcılar sosyal medya linkleri ve biyografi ekleyebilir

## Kurulum

### Gereksinimler

- Python 3.8+
- MySQL veritabanı
- pip

### Adımlar

1. Projeyi klonlayın veya indirin

2. Gerekli paketleri yükleyin:
```bash
pip install -r requirements.txt
```

3. MySQL veritabanını oluşturun:
```sql
CREATE DATABASE infu2;
```

4. `config.py` dosyasında veritabanı bağlantı bilgilerinizi güncelleyin:
```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://kullanici_adi:sifre@localhost/infu2'
```

5. Uygulamayı çalıştırın:
```bash
python app.py
```

6. Tarayıcınızda `http://localhost:5000` adresine gidin

## Varsayılan Admin Hesabı

İlk çalıştırmada otomatik olarak oluşturulur:
- **Kullanıcı Adı**: admin
- **Şifre**: admin123

**ÖNEMLİ**: Üretim ortamında mutlaka şifreyi değiştirin!

## Kullanım

### Reklamveren Olarak

1. Kayıt olurken "Reklamveren" rolünü seçin
2. Reklamveren panelinden yeni reklam teklifi oluşturun
3. Influencer başvurularını inceleyin ve onaylayın/reddedin

### Influencer Olarak

1. Kayıt olurken "Influencer" rolünü seçin
2. Aktif reklam tekliflerini görüntüleyin
3. İlgilendiğiniz tekliflere başvuru yapın
4. Başvuru durumunuzu takip edin

### Admin Olarak

1. Admin panelinden reklamveren onaylı başvuruları görüntüleyin
2. Anlaşmaları onaylayın veya reddedin
3. Sistem genelinde kontrol sağlayın

## Veritabanı Yapısı

- **users**: Kullanıcı bilgileri
- **profiles**: Kullanıcı profilleri (sosyal medya linkleri, biyografi)
- **ad_offers**: Reklam teklifleri
- **applications**: Influencer başvuruları
- **agreements**: Admin onaylı anlaşmalar

## Teknolojiler

- Flask 2.3.3
- SQLAlchemy (ORM)
- MySQL (Veritabanı)
- Bootstrap 5 (Frontend)
- Flask-Login (Kimlik doğrulama)
- Flask-WTF (Form yönetimi)

## Güvenlik Notları

- Üretim ortamında `SECRET_KEY` değerini değiştirin
- Veritabanı şifrelerini güvenli tutun
- Admin şifresini mutlaka değiştirin
- HTTPS kullanın

## Lisans

Bu proje eğitim amaçlıdır.

