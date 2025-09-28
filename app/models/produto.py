from app import db

class Produto(db.Model):
    __tablename__ = 'produtos'

    id_produto = db.Column(db.Integer, primary_key=True)
    descricao = db.Column(db.String(200), nullable=False)
    codigo_barras = db.Column(db.String(50), unique=True)
    preco_venda = db.Column(db.Float, nullable=False)
    preco_custo = db.Column(db.Float, nullable=False)
    estoque_atual = db.Column(db.Float, default=0.0)
    estoque_minimo = db.Column(db.Float, default=0.0)
    
    id_fornecedor = db.Column(db.Integer, db.ForeignKey('fornecedores.id_fornecedor'))

    # Relacionamentos
    fornecedor = db.relationship('Fornecedor', back_populates='produtos')

    def __repr__(self):
        return f'<Produto {self.descricao}>'