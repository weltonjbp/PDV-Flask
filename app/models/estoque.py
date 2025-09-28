from app import db
from datetime import datetime

class MovimentacaoEstoque(db.Model):
    __tablename__ = 'movimentacoes_estoque'

    id_mov = db.Column(db.Integer, primary_key=True)
    id_produto = db.Column(db.Integer, db.ForeignKey('produtos.id_produto'), nullable=False)
    tipo = db.Column(db.String(10), nullable=False) # 'entrada', 'saida', 'ajuste'
    quantidade = db.Column(db.Float, nullable=False)
    data_mov = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    origem = db.Column(db.String(50)) # Ex: 'Venda ID: 5', 'Compra ID: 12'
    id_ref = db.Column(db.Integer) # ID da venda ou compra relacionada

    # Relacionamento
    produto = db.relationship('Produto')