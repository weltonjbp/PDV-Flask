# Gmap Sistemas/app/models/pagamento.py

from app import db

class Pagamento(db.Model):
    __tablename__ = 'pagamentos'

    id = db.Column(db.Integer, primary_key=True)
    id_venda = db.Column(db.Integer, db.ForeignKey('vendas.id_venda'), nullable=False)
    forma = db.Column(db.String(50), nullable=False) # Ex: 'Dinheiro', 'PIX'
    valor = db.Column(db.Float, nullable=False)

    venda = db.relationship('Venda', back_populates='pagamentos')

    def __repr__(self):
        return f'<Pagamento {self.id} - Venda {self.id_venda} - R$ {self.valor}>'