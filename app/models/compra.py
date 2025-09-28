from app import db
from datetime import datetime

class Compra(db.Model):
    __tablename__ = 'compras'

    id_compra = db.Column(db.Integer, primary_key=True)
    id_fornecedor = db.Column(db.Integer, db.ForeignKey('fornecedores.id_fornecedor'), nullable=False)
    data_compra = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    valor_total = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False) # 'pago' ou 'em aberto'

    # Relacionamentos
    fornecedor = db.relationship('Fornecedor', back_populates='compras')
    itens = db.relationship('ItemCompra', back_populates='compra', cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<Compra ID {self.id_compra}>'

class ItemCompra(db.Model):
    __tablename__ = 'itens_compra'

    id_item = db.Column(db.Integer, primary_key=True)
    id_compra = db.Column(db.Integer, db.ForeignKey('compras.id_compra'), nullable=False)
    id_produto = db.Column(db.Integer, db.ForeignKey('produtos.id_produto'), nullable=False)
    quantidade = db.Column(db.Float, nullable=False)
    preco_unitario = db.Column(db.Float, nullable=False)

    # Relacionamentos
    compra = db.relationship('Compra', back_populates='itens')
    produto = db.relationship('Produto')