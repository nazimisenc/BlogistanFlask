from . import db
from datetime import datetime


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    profile_picture = db.Column(db.String(150), nullable=True)
    
class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.Text,nullable=False)
    phone = db.Column(db.Text,nullable=False)
    email = db.Column(db.Text,nullable=False)
    message = db.Column(db.Text,nullable=False)    

class Blog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.Text,nullable=False)
    category = db.Column(db.Text,nullable=False)
    content = db.Column(db.Text,nullable=False)
    author = db.Column(db.Text,nullable=False)
    likes = db.Column(db.Integer, default=0)  # Beğenme sayısı alanı
    
class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    blog_id = db.Column(db.Integer, db.ForeignKey('blog.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(50), nullable=False)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)

    blog = db.relationship('Blog', backref=db.backref('comments', lazy=True))