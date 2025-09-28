from app import db

class Fornecedor(db.Model):
    __tablename__ = 'fornecedores'

    id_fornecedor = db.Column(db.Integer, primary_key=True)
    nome_razao = db.Column(db.String(150), nullable=False)
    cnpj = db.Column(db.String(18), unique=True)
    endereco = db.Column(db.String(255))
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(120))

    # Relacionamentos
    produtos = db.relationship('Produto', back_populates='fornecedor')
    compras = db.relationship('Compra', back_populates='fornecedor')
    contas_pagar = db.relationship('ContaPagar', back_populates='fornecedor')

    def __repr__(self):
        return f'<Fornecedor {self.nome_razao}>'