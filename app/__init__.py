from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_session import Session
from os import path
from flask_admin.contrib.sqla import ModelView
from flask_admin import Admin
from flask_babel import Babel
from flask_mail import Mail, Message

db = SQLAlchemy()
DB_NAME = "blogistan.db"

mail = Mail()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'blogist'
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'
    
    app.config['MAIL_SERVER'] = 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = 'blogistanflask@gmail.com'
    app.config['MAIL_PASSWORD'] = 'ryqvvtzfjayzhynm.'
    mail.init_app(app)
    
    db.init_app(app)
    babel = Babel(app)
    
    admin = Admin(app, name='Blogistan Admin Panel', template_mode='bootstrap4')

    from .routes import views
    app.register_blueprint(views, url_prefix='/')

    from .models import User,Contact,Blog,Comment
    admin.add_view(ModelView(User, db.session))
    admin.add_view(ModelView(Contact, db.session))
    admin.add_view(ModelView(Blog, db.session))
    admin.add_view(ModelView(Comment, db.session))
    
    create_database(app)

    return app

def create_database(app):
    with app.app_context():
        if not path.exists('app/' + DB_NAME):
            db.create_all()
            print('Created Database!')
