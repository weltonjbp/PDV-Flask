from app import db
from datetime import datetime

class ContaReceber(db.Model):
    __tablename__ = 'contas_receber'

    id_conta = db.Column(db.Integer, primary_key=True)
    id_venda = db.Column(db.Integer, db.ForeignKey('vendas.id_venda'), nullable=False)
    id_cliente = db.Column(db.Integer, db.ForeignKey('clientes.id_cliente'), nullable=False)
    valor = db.Column(db.Float, nullable=False)
    valor_pago = db.Column(db.Float, default=0.0)
    data_vencimento = db.Column(db.DateTime, nullable=False)
    data_pagamento = db.Column(db.DateTime)
    status = db.Column(db.String(20), nullable=False) # 'em aberto', 'pago', 'atrasado'
    
    # Relacionamentos
    venda = db.relationship('Venda')
    cliente = db.relationship('Cliente', back_populates='contas_receber')

class ContaPagar(db.Model):
    __tablename__ = 'contas_pagar'

    id_conta = db.Column(db.Integer, primary_key=True)
    id_compra = db.Column(db.Integer, db.ForeignKey('compras.id_compra'))
    id_fornecedor = db.Column(db.Integer, db.ForeignKey('fornecedores.id_fornecedor'), nullable=False)
    valor = db.Column(db.Float, nullable=False)
    data_vencimento = db.Column(db.DateTime, nullable=False)
    data_pagamento = db.Column(db.DateTime)
    status = db.Column(db.String(20), nullable=False) # 'em aberto', 'pago', 'atrasado'

    # Relacionamentos
    compra = db.relationship('Compra')
    fornecedor = db.relationship('Fornecedor', back_populates='contas_pagar')