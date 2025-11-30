from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from sqlalchemy import text
from models import db, User, Profile, AdOffer, Application, Agreement
from forms import LoginForm, RegisterForm, ProfileForm, AdOfferForm, ApplicationForm, AgreementAdminForm
from config import Config
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Lütfen giriş yapın.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Context processor - tüm template'lere session modunu ekle
@app.context_processor
def inject_user_mode():
    if current_user.is_authenticated and not current_user.is_admin():
        return {'current_mode': session.get('user_mode', 'influencer')}
    return {'current_mode': 'influencer'}

# Ana sayfa
@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('view_profile', user_id=current_user.id))
    return render_template('index.html')

# Giriş
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            # Varsayılan modu ayarla (eğer yoksa)
            if 'user_mode' not in session:
                session['user_mode'] = 'influencer'
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        flash('Kullanıcı adı veya şifre hatalı.', 'danger')
    return render_template('login.html', form=form)

# Kayıt
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Bu kullanıcı adı zaten kullanılıyor.', 'danger')
            return render_template('register.html', form=form)
        if User.query.filter_by(email=form.email.data).first():
            flash('Bu e-posta adresi zaten kullanılıyor.', 'danger')
            return render_template('register.html', form=form)
        
        user = User(
            username=form.username.data,
            email=form.email.data,
            role='user'  # Varsayılan rol
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        
        # Profil oluştur
        profile = Profile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()
        
        flash('Kayıt başarılı! Giriş yapabilirsiniz.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

# Çıkış
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Başarıyla çıkış yapıldı.', 'success')
    return redirect(url_for('index'))

# Panel modu değiştirme (toggle)
@app.route('/toggle_mode', methods=['POST'])
@login_required
def toggle_mode():
    if current_user.is_admin():
        flash('Admin kullanıcıları için bu özellik kullanılamaz.', 'warning')
        return redirect(url_for('admin_dashboard'))
    
    current_mode = session.get('user_mode', 'influencer')
    new_mode = 'advertiser' if current_mode == 'influencer' else 'influencer'
    session['user_mode'] = new_mode
    
    # Yeni moda göre ilgili dashboard'a yönlendir
    if new_mode == 'advertiser':
        return redirect(url_for('advertiser_dashboard'))
    else:
        return redirect(url_for('influencer_dashboard'))

# Profil görüntüleme
@app.route('/profile/<int:user_id>')
@login_required
def view_profile(user_id):
    user = User.query.get_or_404(user_id)
    profile = user.profile
    
    # Kullanıcının teklifleri (herkes reklamveren olabilir)
    ad_offers = AdOffer.query.filter_by(advertiser_id=user.id).order_by(AdOffer.created_at.desc()).all()
    
    # Kullanıcının başvuruları (herkes influencer olabilir)
    applications = Application.query.filter_by(influencer_id=user.id).order_by(Application.created_at.desc()).all()
    
    # Başvuruları agreement bilgisiyle birlikte hazırla
    applications_with_agreement = []
    for app in applications:
        agreement = app.agreement
        # İşi bitirebilir mi? (reklamveren onaylı ve henüz bitirilmemiş)
        status_lower = app.status.lower().replace('ı', 'i').replace('ğ', 'g').replace('ü', 'u').replace('ş', 's').replace('ö', 'o').replace('ç', 'c')
        can_complete = (('approved_by_advertiser' in status_lower or 'approved_by_advertis' in status_lower) and agreement and not agreement.completed_by_influencer)
        
        applications_with_agreement.append({
            'application': app,
            'agreement': agreement,
            'can_complete': can_complete
        })
    
    return render_template('view_profile.html', 
                         user=user, 
                         profile=profile, 
                         ad_offers=ad_offers, 
                         applications_with_agreement=applications_with_agreement)

# Profil düzenleme
@app.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    profile = current_user.profile
    if not profile:
        profile = Profile(user_id=current_user.id)
        db.session.add(profile)
        db.session.commit()
    
    form = ProfileForm(obj=profile)
    
    if form.validate_on_submit():
        form.populate_obj(profile)
        profile.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Profil başarıyla güncellendi.', 'success')
        return redirect(url_for('view_profile', user_id=current_user.id))
    return render_template('edit_profile.html', form=form)

# REKLAMVEREN PANELİ
@app.route('/advertiser/dashboard')
@login_required
def advertiser_dashboard():
    if current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    # Session'da modu ayarla
    session['user_mode'] = 'advertiser'
    
    ad_offers = AdOffer.query.filter_by(advertiser_id=current_user.id).order_by(AdOffer.created_at.desc()).all()
    return render_template('advertiser/dashboard.html', ad_offers=ad_offers)

# Reklam teklifi oluşturma
@app.route('/advertiser/offer/create', methods=['GET', 'POST'])
@login_required
def create_ad_offer():
    if current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    form = AdOfferForm()
    if form.validate_on_submit():
        # Blockchain campaign ID'yi al
        blockchain_campaign_id = request.form.get('blockchain_campaign_id', '')
        
        ad_offer = AdOffer(
            advertiser_id=current_user.id,
            title=form.title.data,
            description=form.description.data,
            reward=form.reward.data,
            required_likes=form.required_likes.data,
            required_views=form.required_views.data,
            required_comments=form.required_comments.data,
            required_shares=form.required_shares.data,
            blockchain_campaign_id=blockchain_campaign_id if blockchain_campaign_id else None
        )
        db.session.add(ad_offer)
        db.session.commit()
        flash('Reklam teklifi başarıyla oluşturuldu.', 'success')
        return redirect(url_for('advertiser_dashboard'))
    return render_template('advertiser/create_offer.html', form=form)

# Reklam teklifi detay ve başvurular
@app.route('/advertiser/offer/<int:offer_id>')
@login_required
def advertiser_offer_detail(offer_id):
    if current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    ad_offer = AdOffer.query.get_or_404(offer_id)
    if ad_offer.advertiser_id != current_user.id:
        flash('Bu teklife erişim yetkiniz yok.', 'danger')
        return redirect(url_for('advertiser_dashboard'))
    
    applications = Application.query.filter_by(ad_offer_id=offer_id).all()
    return render_template('advertiser/offer_detail.html', ad_offer=ad_offer, applications=applications)

# Reklamveren başvuruyu onaylama/reddetme
@app.route('/advertiser/application/<int:application_id>/<action>', methods=['POST'])
@login_required
def advertiser_application_action(application_id, action):
    if current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    application = Application.query.get_or_404(application_id)
    ad_offer = application.ad_offer
    
    if ad_offer.advertiser_id != current_user.id:
        flash('Bu başvuruya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('advertiser_dashboard'))
    
    if action == 'approve':
        # Bu ilan için zaten onaylanmış bir başvuru var mı kontrol et
        existing_approved = Application.query.filter_by(
            ad_offer_id=ad_offer.id,
            status='approved_by_advertiser'
        ).first()
        
        # Eğer başka bir başvuru onaylanmışsa ve bu başvuru o değilse, onaylamayı engelle
        if existing_approved and existing_approved.id != application.id:
            flash('Bu ilan için zaten bir başvuru onaylanmış. Sadece bir başvuru onaylanabilir.', 'warning')
            return redirect(url_for('advertiser_offer_detail', offer_id=ad_offer.id))
        
        # Eğer bu başvuru zaten onaylanmışsa, tekrar onaylamaya gerek yok
        if application.status == 'approved_by_advertiser':
            flash('Bu başvuru zaten onaylanmış.', 'info')
            return redirect(url_for('advertiser_offer_detail', offer_id=ad_offer.id))
        
        application.status = 'approved_by_advertiser'
        # Agreement oluştur
        if not application.agreement:
            agreement = Agreement(application_id=application.id)
            db.session.add(agreement)
        flash('Başvuru onaylandı. Admin onayı bekleniyor.', 'success')
    elif action == 'reject':
        application.status = 'rejected_by_advertiser'
        flash('Başvuru reddedildi.', 'info')
    
    db.session.commit()
    return redirect(url_for('advertiser_offer_detail', offer_id=ad_offer.id))

# INFLUENCER PANELİ
@app.route('/influencer/dashboard')
@login_required
def influencer_dashboard():
    if current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    # Session'da modu ayarla
    session['user_mode'] = 'influencer'
    
    # Tüm aktif teklifleri göster (başvurulabilecek teklifler)
    ad_offers = AdOffer.query.filter_by(status='active').all()
    # Kendi başvurularını al
    my_applications = Application.query.filter_by(influencer_id=current_user.id).order_by(Application.created_at.desc()).all()
    applied_offer_ids = [app.ad_offer_id for app in my_applications]
    
    # Her teklif için onaylanmış başvuru var mı kontrol et
    offers_with_status = []
    for offer in ad_offers:
        approved_app = Application.query.filter_by(
            ad_offer_id=offer.id,
            status='approved_by_advertiser'
        ).first()
        user_app = next((app for app in my_applications if app.ad_offer_id == offer.id), None)
        is_closed = approved_app is not None and (user_app is None or user_app.id != approved_app.id)
        offers_with_status.append({
            'offer': offer,
            'is_closed': is_closed,
            'user_application': user_app,
            'approved_application': approved_app
        })
    
    # Başvuruları duruma göre kategorize et
    applications_by_status = {
        'all': my_applications,
        'pending': [app for app in my_applications if app.status == 'pending'],
        'approved': [app for app in my_applications if app.status == 'approved_by_advertiser' or app.status == 'approved_by_admin'],
        'rejected': [app for app in my_applications if app.status == 'rejected_by_advertiser' or app.status == 'rejected_by_admin'],
        'completed': []
    }
    
    # Tamamlanan işleri bul (agreement'lerden)
    for app in my_applications:
        if app.agreement and app.agreement.completed_by_influencer:
            applications_by_status['completed'].append(app)
    
    return render_template('influencer/dashboard.html', 
                         offers_with_status=offers_with_status,
                         applied_offer_ids=applied_offer_ids, 
                         my_applications=my_applications,
                         applications_by_status=applications_by_status)

# Influencer teklif detayı
@app.route('/influencer/offer/<int:offer_id>')
@login_required
def influencer_offer_detail(offer_id):
    if current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    ad_offer = AdOffer.query.get_or_404(offer_id)
    advertiser = ad_offer.advertiser
    advertiser_profile = advertiser.profile
    
    # Bu teklife daha önce başvuru yapılmış mı?
    existing_application = Application.query.filter_by(
        influencer_id=current_user.id,
        ad_offer_id=offer_id
    ).first()
    
    # Bu ilan için onaylanmış başvuru var mı?
    approved_application = Application.query.filter_by(
        ad_offer_id=offer_id,
        status='approved_by_advertiser'
    ).first()
    
    # Başvurular kapatıldı mı? (onaylanmış başvuru varsa ve bu kullanıcının başvurusu değilse)
    applications_closed = approved_application is not None and (existing_application is None or existing_application.id != approved_application.id)
    
    return render_template('influencer/offer_detail.html', 
                         ad_offer=ad_offer, 
                         advertiser=advertiser,
                         advertiser_profile=advertiser_profile,
                         existing_application=existing_application,
                         applications_closed=applications_closed,
                         approved_application=approved_application)

# Influencer başvuru yapma
@app.route('/influencer/offer/<int:offer_id>/apply', methods=['GET', 'POST'])
@login_required
def apply_to_offer(offer_id):
    if current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    ad_offer = AdOffer.query.get_or_404(offer_id)
    
    # Bu ilan için onaylanmış başvuru var mı?
    approved_application = Application.query.filter_by(
        ad_offer_id=offer_id,
        status='approved_by_advertiser'
    ).first()
    
    if approved_application:
        flash('Bu ilan için başvurular kapatıldı. Başka bir influencer\'ın başvurusu onaylandı.', 'warning')
        return redirect(url_for('influencer_offer_detail', offer_id=offer_id))
    
    # Daha önce başvuru yapılmış mı?
    existing_application = Application.query.filter_by(
        influencer_id=current_user.id,
        ad_offer_id=offer_id
    ).first()
    
    if existing_application:
        flash('Bu teklife zaten başvuru yaptınız.', 'warning')
        return redirect(url_for('influencer_offer_detail', offer_id=offer_id))
    
    form = ApplicationForm()
    if form.validate_on_submit():
        # Stellar wallet adresini al
        stellar_address = request.form.get('stellar_address', '').strip()
        
        application = Application(
            influencer_id=current_user.id,
            ad_offer_id=offer_id,
            message=form.message.data,
            stellar_address=stellar_address if stellar_address else None
        )
        db.session.add(application)
        db.session.commit()
        flash('Başvurunuz başarıyla gönderildi.', 'success')
        return redirect(url_for('influencer_dashboard'))
    
    return render_template('influencer/apply.html', form=form, ad_offer=ad_offer)

# Influencer işi bitirdiğini bildirme
@app.route('/influencer/application/<int:application_id>/complete', methods=['POST'])
@login_required
def complete_work(application_id):
    if current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    application = Application.query.get_or_404(application_id)
    
    # Sadece kendi başvurusunu tamamlayabilir
    if application.influencer_id != current_user.id:
        flash('Bu başvuruya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('view_profile', user_id=current_user.id))
    
    # Kanıt/açıklama al
    completion_proof = request.form.get('completion_proof', '').strip()
    
    # Sadece reklamveren tarafından onaylanmış başvurular tamamlanabilir
    status_lower = application.status.lower().replace('ı', 'i').replace('ğ', 'g').replace('ü', 'u').replace('ş', 's').replace('ö', 'o').replace('ç', 'c')
    if 'approved_by_advertiser' not in status_lower and 'approved_by_advertis' not in status_lower:
        flash('Bu iş henüz reklamveren onayı almadı.', 'warning')
        return redirect(url_for('view_profile', user_id=current_user.id))
    
    # Agreement oluştur veya güncelle
    agreement = application.agreement
    if not agreement:
        agreement = Agreement(application_id=application.id)
        db.session.add(agreement)
    
    agreement.completed_by_influencer = True
    agreement.completed_at = datetime.utcnow()
    agreement.completion_proof = completion_proof if completion_proof else None
    db.session.commit()
    
    flash('Göreviniz başarıyla teslim edildi. Admin kontrolü bekleniyor.', 'success')
    return redirect(url_for('view_profile', user_id=current_user.id))

# ADMIN PANELİ
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('index'))
    
    # Reklamveren tarafından onaylanmış başvurular (onay bekleyen)
    # Tüm anlaşmaları al (iptal edilmemiş olanlar)
    all_agreements = Agreement.query.all()
    pending_agreements = []
    all_agreements_list = []
    
    for agreement in all_agreements:
        app = agreement.application
        status_lower = app.status.lower().replace('ı', 'i').replace('ğ', 'g').replace('ü', 'u').replace('ş', 's').replace('ö', 'o').replace('ç', 'c')
        
        # İptal edilmiş olanları atla
        if 'cancelled_by_admin' in status_lower or app.status == 'completed':
            continue
            
        # Onay bekleyen anlaşmalar (reklamveren onayladı, admin onayı bekliyor)
        if 'approved_by_advertiser' in status_lower or 'approved_by_advertis' in status_lower:
            if not agreement.admin_approved and not agreement.admin_rejected:
                pending_agreements.append({
                    'application': app,
                    'agreement': agreement,
                    'influencer': app.influencer,
                    'advertiser': app.ad_offer.advertiser,
                    'ad_offer': app.ad_offer
                })
        
        # Tüm anlaşmaları listeye ekle (iptal butonu için)
        all_agreements_list.append({
            'application': app,
            'agreement': agreement,
            'influencer': app.influencer,
            'advertiser': app.ad_offer.advertiser,
            'ad_offer': app.ad_offer
        })
    
    # Tamamlanan işler (influencer tarafından teslim edilmiş, admin kontrolü bekliyor)
    # Reklamveren onaylı ve influencer tarafından tamamlanmış başvurular
    all_applications = Application.query.all()
    completed_agreements = []
    for app in all_applications:
        agreement = app.agreement
        if agreement and agreement.completed_by_influencer:
            # Sadece henüz admin final onayı vermemiş olanları göster
            status_lower = app.status.lower().replace('ı', 'i').replace('ğ', 'g').replace('ü', 'u').replace('ş', 's').replace('ö', 'o').replace('ç', 'c')
            if ('approved_by_advertiser' in status_lower or 'approved_by_advertis' in status_lower) and app.status != 'completed':
                completed_agreements.append({
                    'application': app,
                    'agreement': agreement,
                    'influencer': app.influencer,
                    'advertiser': app.ad_offer.advertiser,
                    'ad_offer': app.ad_offer
                })
    
    return render_template('admin/dashboard.html', 
                         pending_agreements=pending_agreements,
                         completed_agreements=completed_agreements,
                         all_agreements=all_agreements_list)

# Admin anlaşmayı onaylama/reddetme
@app.route('/admin/agreement/<int:agreement_id>/action', methods=['POST'])
@login_required
def admin_agreement_action(agreement_id):
    if not current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('index'))
    
    agreement = Agreement.query.get_or_404(agreement_id)
    
    admin_approved = request.form.get('admin_approved') == 'y'
    admin_rejected = request.form.get('admin_rejected') == 'y'
    admin_notes = request.form.get('admin_notes', '')
    
    if admin_approved:
        agreement.admin_approved = True
        agreement.admin_rejected = False
        agreement.application.status = 'approved_by_admin'
        flash('Anlaşma onaylandı.', 'success')
    elif admin_rejected:
        agreement.admin_rejected = True
        agreement.admin_approved = False
        agreement.completed_by_influencer = False
        agreement.completed_at = None
        agreement.application.status = 'rejected_by_admin'
        flash('Anlaşma reddedildi.', 'info')
    
    if admin_notes:
        agreement.admin_notes = admin_notes
    
    agreement.updated_at = datetime.utcnow()
    db.session.commit()
    
    return redirect(url_for('admin_dashboard'))

# Admin tamamlanan işi onaylama/reddetme (hızlı karar)
@app.route('/admin/completed/<int:agreement_id>/verify', methods=['POST'])
@login_required
def admin_verify_completed(agreement_id):
    if not current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('index'))
    
    agreement = Agreement.query.get_or_404(agreement_id)
    
    action = request.form.get('action')
    
    if action == 'approve':
        # İşi başarıyla tamamlandı olarak işaretle
        agreement.application.status = 'completed'
        agreement.admin_approved = True
        flash('İş başarıyla tamamlandı olarak onaylandı.', 'success')
    elif action == 'reject':
        # İşi reddet - influencer tekrar teslim edebilsin
        agreement.admin_rejected = True
        agreement.completed_by_influencer = False
        agreement.completed_at = None
        # Status'u approved_by_advertiser'a geri döndür ki influencer tekrar teslim edebilsin
        status_lower = agreement.application.status.lower().replace('ı', 'i').replace('ğ', 'g').replace('ü', 'u').replace('ş', 's').replace('ö', 'o').replace('ç', 'c')
        if 'approved_by_admin' not in status_lower:
            agreement.application.status = 'approved_by_advertiser'
        agreement.admin_approved = False
        flash('İş tamamlanması reddedildi. Influencer tekrar görevi teslim edebilir.', 'info')
    
    agreement.updated_at = datetime.utcnow()
    db.session.commit()
    
    return redirect(url_for('admin_dashboard'))

# Admin işi iptal etme
@app.route('/admin/agreement/<int:agreement_id>/cancel', methods=['POST'])
@login_required
def admin_cancel_agreement(agreement_id):
    if not current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok.', 'danger')
        return redirect(url_for('index'))
    
    agreement = Agreement.query.get_or_404(agreement_id)
    app = agreement.application
    
    # Admin onayından sonraki aşamada (completed) iptal edilemez
    if app.status == 'completed':
        flash('Tamamlanmış işler iptal edilemez.', 'warning')
        return redirect(url_for('admin_dashboard'))
    
    # İşi iptal et
    app.status = 'cancelled_by_admin'
    agreement.admin_rejected = True
    agreement.admin_approved = False
    agreement.completed_by_influencer = False
    agreement.completed_at = None
    agreement.updated_at = datetime.utcnow()
    
    db.session.commit()
    flash('İş başarıyla iptal edildi.', 'success')
    
    return redirect(url_for('admin_dashboard'))

# Veritabanı oluşturma ve ilk admin kullanıcısı
def init_db():
    with app.app_context():
        db.create_all()
        
        # Agreements tablosuna yeni kolonları ekle (eğer yoksa)
        try:
            # completed_by_influencer kolonunu kontrol et ve ekle
            result = db.session.execute(text("SHOW COLUMNS FROM agreements LIKE 'completed_by_influencer'"))
            if not result.fetchone():
                db.session.execute(text("ALTER TABLE agreements ADD COLUMN completed_by_influencer BOOLEAN DEFAULT FALSE"))
                db.session.commit()
                print("✓ completed_by_influencer kolonu eklendi")
            
            # completed_at kolonunu kontrol et ve ekle
            result = db.session.execute(text("SHOW COLUMNS FROM agreements LIKE 'completed_at'"))
            if not result.fetchone():
                db.session.execute(text("ALTER TABLE agreements ADD COLUMN completed_at DATETIME NULL"))
                db.session.commit()
                print("✓ completed_at kolonu eklendi")
            
            # completion_proof kolonunu kontrol et ve ekle
            result = db.session.execute(text("SHOW COLUMNS FROM agreements LIKE 'completion_proof'"))
            if not result.fetchone():
                db.session.execute(text("ALTER TABLE agreements ADD COLUMN completion_proof TEXT NULL"))
                db.session.commit()
                print("✓ completion_proof kolonu eklendi")
        except Exception as e:
            print(f"Migration hatası (normal olabilir): {e}")
            db.session.rollback()
        
        # İlk admin kullanıcısını oluştur (eğer yoksa)
        if not User.query.filter_by(role='admin').first():
            admin = User(
                username='admin',
                email='admin@example.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            
            profile = Profile(user_id=admin.id)
            db.session.add(profile)
            db.session.commit()

@app.route('/demo')
def demo():
    return render_template('demo.html')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)

