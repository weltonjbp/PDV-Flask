# Gmap Sistemas/app/models/venda.py

from app import db
from datetime import datetime

class Venda(db.Model):
    __tablename__ = 'vendas'

    id_venda = db.Column(db.Integer, primary_key=True)
    id_caixa = db.Column(db.Integer, db.ForeignKey('caixa.id_caixa'), nullable=False)
    id_cliente = db.Column(db.Integer, db.ForeignKey('clientes.id_cliente'))
    data_venda = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    valor_total = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False)

    valor_subtotal = db.Column(db.Float, nullable=False)
    desconto = db.Column(db.Float, default=0.0)
    acrescimo = db.Column(db.Float, default=0.0)
    valor_recebido = db.Column(db.Float)
    troco = db.Column(db.Float)
    codigo_barras_venda = db.Column(db.String(100), unique=True, nullable=True)
    # Relacionamentos
    caixa = db.relationship('Caixa', back_populates='vendas')
    cliente = db.relationship('Cliente', back_populates='vendas')
    itens = db.relationship('ItemVenda', back_populates='venda', cascade="all, delete-orphan")
    pagamentos = db.relationship('Pagamento', back_populates='venda', cascade="all, delete-orphan")


    def __repr__(self):
        return f'<Venda ID {self.id_venda}>'

class ItemVenda(db.Model):
    __tablename__ = 'itens_venda'
    
    id_item = db.Column(db.Integer, primary_key=True)
    id_venda = db.Column(db.Integer, db.ForeignKey('vendas.id_venda'), nullable=False)
    id_produto = db.Column(db.Integer, db.ForeignKey('produtos.id_produto'), nullable=False)
    quantidade = db.Column(db.Float, nullable=False)
    preco_unitario = db.Column(db.Float, nullable=False)
    desconto = db.Column(db.Float, default=0.0)
    subtotal = db.Column(db.Float, nullable=False)

    # Relacionamentos
    venda = db.relationship('Venda', back_populates='itens')
    produto = db.relationship('Produto')