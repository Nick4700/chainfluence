from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'advertiser', 'employer', 'influencer'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    profile = db.relationship('Profile', backref='user', uselist=False, cascade='all, delete-orphan')
    ad_offers = db.relationship('AdOffer', backref='advertiser', lazy='dynamic', foreign_keys='AdOffer.advertiser_id')
    applications = db.relationship('Application', backref='influencer', lazy='dynamic', foreign_keys='Application.influencer_id')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_advertiser(self):
        # Admin hariç herkes reklamveren olabilir
        return self.role != 'admin'
    
    def is_employer(self):
        return False  # Artık kullanılmıyor
    
    def is_influencer(self):
        # Admin hariç herkes influencer olabilir
        return self.role != 'admin'
    
    def has_role(self):
        return True  # Herkesin rolü var
    
    def get_role_display(self):
        if self.role == 'admin':
            return 'Admin'
        elif self.role == 'advertiser':
            return 'Reklamveren'
        elif self.role == 'employer':
            return 'İşveren'
        elif self.role == 'influencer':
            return 'Influencer'
        return self.role

class Profile(db.Model):
    __tablename__ = 'profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    bio = db.Column(db.Text)
    instagram_link = db.Column(db.String(255))
    youtube_link = db.Column(db.String(255))
    tiktok_link = db.Column(db.String(255))
    twitter_link = db.Column(db.String(255))
    other_social_media = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Profile {self.user_id}>'

class AdOffer(db.Model):
    __tablename__ = 'ad_offers'
    
    id = db.Column(db.Integer, primary_key=True)
    advertiser_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    reward = db.Column(db.Float, nullable=False)
    required_likes = db.Column(db.Integer, default=0)
    required_views = db.Column(db.Integer, default=0)
    required_comments = db.Column(db.Integer, default=0)
    required_shares = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='active')  # 'active', 'closed', 'completed'
    blockchain_campaign_id = db.Column(db.String(100), nullable=True)  # Blockchain'den dönen campaign ID
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    applications = db.relationship('Application', backref='ad_offer', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<AdOffer {self.title}>'

class Application(db.Model):
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    influencer_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    ad_offer_id = db.Column(db.Integer, db.ForeignKey('ad_offers.id', ondelete='CASCADE'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved_by_advertiser', 'rejected_by_advertiser', 'approved_by_admin', 'rejected_by_admin'
    message = db.Column(db.Text)
    stellar_address = db.Column(db.String(100), nullable=True)  # Influencer'ın Stellar wallet adresi
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    agreement = db.relationship('Agreement', backref='application', uselist=False, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Application {self.id}>'

class Agreement(db.Model):
    __tablename__ = 'agreements'
    
    id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.id', ondelete='CASCADE'), unique=True, nullable=False)
    admin_approved = db.Column(db.Boolean, default=False)
    admin_rejected = db.Column(db.Boolean, default=False)
    completed_by_influencer = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    completion_proof = db.Column(db.Text, nullable=True)  # Influencer'ın teslim ederken verdiği kanıt/açıklama
    admin_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Agreement {self.id}>'

