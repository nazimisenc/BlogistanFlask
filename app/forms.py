from wtforms import Form,StringField,TextAreaField,IntegerField,PasswordField,validators,SubmitField,SelectField
from wtforms.validators import DataRequired,Length, EqualTo, Email
from flask_wtf import FlaskForm

#Kullanıcı Kayıt Formu
class RegistrationForm(FlaskForm):
    username = StringField('Kullanıcı Adı', validators=[DataRequired(), Length(min=3)])
    email = StringField('Mail', validators=[DataRequired(), Email()])
    password = PasswordField('Şifre', validators=[DataRequired(), Length(min=3)])
    passwordConfirm = PasswordField('Şifre Doğrula', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Kayıt Ol')
    
class LoginForm(Form):
    username = StringField("Username:")
    password = PasswordField("Password:")
    
class BlogForm(FlaskForm):
    title = StringField('Başlık', validators=[DataRequired(), Length(min=3, message='Başlık en az 3 karakter olmalı')])
    category = SelectField('Kategori', choices=[
        ('Teknoloji', 'Teknoloji'),
        ('Sağlık', 'Sağlık'),
        ('Eğitim', 'Eğitim'),
        ('Seyahat', 'Seyahat'),
        ('Yemek', 'Yemek'),
        ('Moda', 'Moda'),
        ('Kişisel gelişim', 'Kişisel Gelişim'),
        ('Finans', 'Finans'),
        ('Spor', 'Spor'),
        ('Bilim', 'Bilim'),
        ('Eğlence', 'Eğlence')
    ], validators=[DataRequired()])
    content = TextAreaField('İçerik', validators=[DataRequired(), Length(min=10, message='İçerik en az 10 karakter olmalı')])
    
class CommentForm(FlaskForm):
    author = StringField('Adınız', validators=[DataRequired(), Length(min=3, message='İsim en az 3 karakter olmalı')])
    comment = TextAreaField('Yorumunuz', validators=[DataRequired(), Length(min=6, message='Yorum en az 6 karakter olmalı!')])
    submit = SubmitField('Gönder 📤')

















    