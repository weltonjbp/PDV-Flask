from app import db

class Empresa(db.Model):
    __tablename__ = 'empresa'

    id = db.Column(db.Integer, primary_key=True)
    razao_social = db.Column(db.String(150), nullable=False)
    nome_fantasia = db.Column(db.String(150))
    cnpj = db.Column(db.String(18), unique=True)
    endereco = db.Column(db.String(255))
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    logo_path = db.Column(db.String(255)) # Caminho para o arquivo do logo

    def __repr__(self):
        return f'<Empresa {self.nome_fantasia or self.razao_social}>'