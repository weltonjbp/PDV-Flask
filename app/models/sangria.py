# Gmap Sistemas/app/models/sangria.py

from app import db
from datetime import datetime

class Sangria(db.Model):
    __tablename__ = 'sangrias'

    id = db.Column(db.Integer, primary_key=True)
    id_caixa = db.Column(db.Integer, db.ForeignKey('caixa.id_caixa'), nullable=False)
    valor = db.Column(db.Float, nullable=False)
    motivo = db.Column(db.String(255), nullable=True)
    data = db.Column(db.DateTime, default=datetime.utcnow)

    # Relacionamento com o Caixa
    caixa = db.relationship('Caixa', back_populates='sangrias')

    def __repr__(self):
        return f'<Sangria ID {self.id} - Valor {self.valor}>'