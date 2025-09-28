from app import db
from datetime import datetime

class Cliente(db.Model):
    __tablename__ = 'clientes'
    
    id_cliente = db.Column(db.Integer, primary_key=True)
    nome_razao = db.Column(db.String(150), nullable=False)
    cpf_cnpj = db.Column(db.String(18), unique=True)
    endereco = db.Column(db.String(255))
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(120), unique=True)
    limite_credito = db.Column(db.Float, default=0.0)
    data_nascimento = db.Column(db.Date, nullable=True)
    # Relacionamentos
    vendas = db.relationship('Venda', back_populates='cliente')
    contas_receber = db.relationship('ContaReceber', back_populates='cliente')

    def __repr__(self):
        return f'<Cliente {self.nome_razao}>'