from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class Role(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    users = db.relationship('User', backref='role', lazy='dynamic')

    def __repr__(self):
        return f'<Role {self.name}>'

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    @property
    def is_admin(self):
        return self.role and self.role.name == 'admin'

    def __repr__(self):
        return f'<User {self.username}>'

class SystemSetting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(64), unique=True, nullable=False)
    value = db.Column(db.String(256))

    def __repr__(self):
        return f'<SystemSetting {self.key}: {self.value}>'

class CapturedNews(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(512), nullable=False)
    summary = db.Column(db.Text)
    source = db.Column(db.String(128))
    original_url = db.Column(db.String(1024), unique=True)
    cover_url = db.Column(db.String(1024))
    content = db.Column(db.Text)  # Legacy, kept for backward compatibility or simple collection
    is_deep_collected = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<CapturedNews {self.title}>'

class CapturedNewsDetail(db.Model):
    __tablename__ = 'captured_news_detail'
    id = db.Column(db.Integer, primary_key=True)
    news_id = db.Column(db.Integer, db.ForeignKey('captured_news.id'), nullable=False, unique=True)
    title = db.Column(db.String(512))
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    news = db.relationship('CapturedNews', backref=db.backref('detail', uselist=False))

    def __repr__(self):
        return f'<CapturedNewsDetail {self.title}>'

class AIEngine(db.Model):
    __tablename__ = 'ai_engine'
    id = db.Column(db.Integer, primary_key=True)
    provider = db.Column(db.String(128), nullable=False) # e.g., OpenAI, DeepSeek, Zhipu
    api_base_url = db.Column(db.String(256), nullable=False)
    api_key = db.Column(db.String(256), nullable=False)
    model_name = db.Column(db.String(128), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<AIEngine {self.provider} - {self.model_name}>'

class ScrapingRule(db.Model):
    __tablename__ = 'rule'
    id = db.Column(db.Integer, primary_key=True)
    site_name = db.Column(db.String(128), nullable=False)
    domain = db.Column(db.String(128)) 
    title_xpath = db.Column(db.String(256))
    content_xpath = db.Column(db.String(256))
    headers = db.Column(db.Text) # JSON string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<ScrapingRule {self.site_name}>'
