# app/models/utilizador.py
from app import db
from flask_login import UserMixin
from passlib.hash import pbkdf2_sha256 as sha256

class Utilizador(db.Model, UserMixin):
    __tablename__ = 'utilizadores'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(80), nullable=False, default='admin') # Ex: user, admin

    def set_password(self, password):
        self.password_hash = sha256.hash(password)

    def check_password(self, password):
        return sha256.verify(password, self.password_hash)

    def __repr__(self):
        return f'<Utilizador {self.username}>'