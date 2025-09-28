# app/__init__.py

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager # 1. Importar a classe
import os

# 2. Criar as instâncias das extensões
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth_bp.login' # Informa qual é a rota de login
login_manager.login_message = "Por favor, faça login para aceder a esta página."
login_manager.login_message_category = "yellow" # Categoria para o alerta do Tailwind

def create_app():
    app = Flask(__name__)
    # ... (as suas configurações de app.config) ...
    app.config['SECRET_KEY'] = 'uma-chave-secreta-muito-forte'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), '..', 'instance', 'erp.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # ...

    # 3. Inicializar as extensões com a aplicação
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app) # Adicione esta linha

    with app.app_context():
        # Importa os models (importante adicionar o novo model de utilizador)
        from .models import cliente, fornecedor, produto, caixa, venda, compra, estoque, financeiro, utilizador

        # Registo dos Blueprints (incluindo o de autenticação)
        from .routes.dashboard_routes import dashboard_bp
        app.register_blueprint(dashboard_bp)

        from .routes.auth_routes import auth_bp
        app.register_blueprint(auth_bp)
        
        # ... (resto dos seus blueprints) ...
        from .routes.clientes_routes import clientes_bp
        app.register_blueprint(clientes_bp, url_prefix='/clientes')
        from .routes.produtos_routes import produtos_bp
        app.register_blueprint(produtos_bp, url_prefix='/produtos')
        from .routes.fornecedores_routes import fornecedores_bp
        app.register_blueprint(fornecedores_bp, url_prefix='/fornecedores')
        from .routes.compras_routes import compras_bp
        app.register_blueprint(compras_bp, url_prefix='/compras')
        from app.routes.vendas_routes import vendas_bp
        app.register_blueprint(vendas_bp, url_prefix="/vendas")
        from .routes.caixa_routes import caixa_bp
        app.register_blueprint(caixa_bp, url_prefix='/caixa')
        from .routes.financeiro_routes import financeiro_bp
        app.register_blueprint(financeiro_bp, url_prefix='/financeiro')
        from .routes.relatorios_routes import relatorios_bp
        app.register_blueprint(relatorios_bp, url_prefix='/relatorios')
        from .routes.empresa_routes import empresa_bp
        app.register_blueprint(empresa_bp, url_prefix='/empresa')


    return app