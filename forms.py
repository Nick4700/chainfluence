from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, FloatField, IntegerField, SelectField, BooleanField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange

class BaseForm(FlaskForm):
    class Meta:
        csrf = False

class LoginForm(BaseForm):
    username = StringField('Kullanıcı Adı', validators=[DataRequired()])
    password = PasswordField('Şifre', validators=[DataRequired()])

class RegisterForm(BaseForm):
    username = StringField('Kullanıcı Adı', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('E-posta', validators=[DataRequired(), Email()])
    password = PasswordField('Şifre', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Şifreyi Tekrarla', validators=[DataRequired(), EqualTo('password')])

class ProfileForm(BaseForm):
    bio = TextAreaField('Biyografi', validators=[Length(max=1000)])
    instagram_link = StringField('Instagram Linki')
    youtube_link = StringField('YouTube Linki')
    tiktok_link = StringField('TikTok Linki')
    twitter_link = StringField('Twitter Linki')
    other_social_media = TextAreaField('Diğer Sosyal Medya Linkleri')

class AdOfferForm(BaseForm):
    title = StringField('Başlık', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Açıklama', validators=[DataRequired()])
    reward = FloatField('Ödül (TL)', validators=[DataRequired(), NumberRange(min=0)])
    required_likes = IntegerField('İstenen Like Sayısı', validators=[NumberRange(min=0)], default=0)
    required_views = IntegerField('İstenen Görüntülenme Sayısı', validators=[NumberRange(min=0)], default=0)
    required_comments = IntegerField('İstenen Yorum Sayısı', validators=[NumberRange(min=0)], default=0)
    required_shares = IntegerField('İstenen Paylaşım Sayısı', validators=[NumberRange(min=0)], default=0)

class ApplicationForm(BaseForm):
    message = TextAreaField('Mesaj (Opsiyonel)', validators=[Length(max=500)])

class AgreementAdminForm(BaseForm):
    admin_approved = BooleanField('Onayla')
    admin_rejected = BooleanField('Reddet')
    admin_notes = TextAreaField('Notlar', validators=[Length(max=500)])

