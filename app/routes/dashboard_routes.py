# Gmap Sistemas/app/routes/dashboard_routes.py

from flask import Blueprint, render_template
from app import db
from app.models.venda import Venda
from app.models.financeiro import ContaPagar
from app.models.produto import Produto
from app.models.cliente import Cliente
from app.models.empresa import Empresa
from sqlalchemy import func, cast, Date, extract
from datetime import datetime, time # <-- 'time' foi importado
from flask_login import login_required

dashboard_bp = Blueprint('dashboard_bp', __name__, template_folder='templates')

@dashboard_bp.route('/')
@login_required
def index():
    hoje = datetime.utcnow().date()
    
    # --- CORREÇÃO: Define o início e o fim do dia em UTC ---
    hoje_inicio = datetime.combine(hoje, time.min)
    hoje_fim = datetime.combine(hoje, time.max)
    
    # --- KPIs ---
    # CORREÇÃO: Usa o filtro .between() para maior compatibilidade
    total_vendido_hoje = db.session.query(func.sum(Venda.valor_total))\
                                     .filter(Venda.data_venda.between(hoje_inicio, hoje_fim))\
                                     .scalar() or 0.0

    # CORREÇÃO: Usa o filtro .between() para maior compatibilidade
    num_vendas_hoje = db.session.query(func.count(Venda.id_venda))\
                                .filter(Venda.data_venda.between(hoje_inicio, hoje_fim))\
                                .scalar() or 0
    
    # Esta consulta está correta e depende dos dados existentes
    total_a_pagar = db.session.query(func.sum(ContaPagar.valor))\
                               .filter(ContaPagar.status == 'em aberto')\
                               .scalar() or 0.0

    # Esta consulta está correta e depende dos dados existentes
    produtos_baixo_estoque = db.session.query(func.count(Produto.id_produto))\
                                       .filter(Produto.estoque_atual <= Produto.estoque_minimo)\
                                       .scalar() or 0

    kpis = {
        'total_vendido_hoje': total_vendido_hoje,
        'num_vendas_hoje': num_vendas_hoje,
        'total_a_pagar': total_a_pagar,
        'produtos_baixo_estoque': produtos_baixo_estoque
    }

    # --- Aniversariantes do Dia ---
    aniversariantes_do_dia = db.session.query(Cliente).filter(
        extract('month', Cliente.data_nascimento) == hoje.month,
        extract('day', Cliente.data_nascimento) == hoje.day
    ).all()
    
    # --- Dados da Empresa ---
    empresa = Empresa.query.first()

    return render_template(
        'dashboard/index.html', 
        kpis=kpis, 
        aniversariantes=aniversariantes_do_dia,
        empresa=empresa
    )