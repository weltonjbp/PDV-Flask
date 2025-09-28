from app import db
from datetime import datetime
from .sangria import Sangria
from .utilizador import Utilizador

class Caixa(db.Model):
    __tablename__ = 'caixa'
    
    id_caixa = db.Column(db.Integer, primary_key=True)
    data_abertura = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    data_fechamento = db.Column(db.DateTime)
    saldo_inicial = db.Column(db.Float, default=0.0)
    saldo_final = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(10), nullable=False) # 'aberto' ou 'fechado'
    id_usuario = db.Column(db.Integer, db.ForeignKey('utilizadores.id'))

    # Relacionamento
    vendas = db.relationship('Venda', back_populates='caixa')
    operador = db.relationship('Utilizador') # Novo relacionamento
    sangrias = db.relationship('Sangria', back_populates='caixa', cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<Caixa ID {self.id_caixa} - {self.status}>'