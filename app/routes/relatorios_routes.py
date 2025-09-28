from flask import Blueprint, render_template, request, Response, flash
from app import db
from app.models.produto import Produto
from app.models.venda import Venda
from app.models.cliente import Cliente
from sqlalchemy import func
from datetime import datetime, time
from flask_login import login_required
from app.utils.decorators import role_required

# Imports para exportação
from openpyxl import Workbook
from io import BytesIO
from app.utils.pdf_utils import gerar_pdf_estoque # Importa a nossa nova função PDF

relatorios_bp = Blueprint('relatorios_bp', __name__, template_folder='templates')

@relatorios_bp.route('/estoque')
@login_required
@role_required('admin')
def relatorio_estoque():
    produtos = Produto.query.order_by(Produto.descricao.asc()).all()
    valor_total_estoque = db.session.query(func.sum(Produto.estoque_atual * Produto.preco_custo)).scalar() or 0.0
    
    export_format = request.args.get('export')
    if export_format:
        if export_format == 'pdf':
            pdf_content = gerar_pdf_estoque(produtos)
            return Response(
                pdf_content,
                mimetype='application/pdf',
                headers={'Content-Disposition': 'attachment;filename=relatorio_estoque.pdf'}
            )
        
        elif export_format == 'xlsx':
            wb = Workbook()
            ws = wb.active if wb.active is not None else wb.create_sheet(title="Posição de Estoque")
            ws.title = "Posição de Estoque"
            ws.append(['ID', 'Descrição', 'Estoque Mínimo', 'Estoque Atual'])
            for produto in produtos:
                ws.append([produto.id_produto, produto.descricao, produto.estoque_minimo, produto.estoque_atual])

            excel_file = BytesIO()
            wb.save(excel_file)
            excel_file.seek(0)

            return Response(
                excel_file,
                headers={
                    'Content-Disposition': 'attachment; filename=relatorio_estoque.xlsx',
                    'Content-type': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                }
            )

    return render_template(
        'relatorios/estoque.html', 
        produtos=produtos, 
        valor_total_estoque=valor_total_estoque
    )

# ... (a sua rota de relatório de vendas continua aqui) ...
@relatorios_bp.route('/vendas-periodo', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def relatorio_vendas_periodo():
    # ... (código do relatório de vendas) ...
    vendas_periodo = []
    total_vendido = 0
    data_inicio_str = ''
    data_fim_str = ''

    if request.method == 'POST':
        data_inicio_str = request.form.get('data_inicio')
        data_fim_str = request.form.get('data_fim')

        if data_inicio_str and data_fim_str:
            try:
                data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d').combine(datetime.strptime(data_inicio_str, '%Y-%m-%d'), time.min)
                data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d').combine(datetime.strptime(data_fim_str, '%Y-%m-%d'), time.max)
                
                query_vendas = Venda.query.filter(
                    Venda.data_venda.between(data_inicio, data_fim)
                ).join(Cliente, Venda.id_cliente == Cliente.id_cliente, isouter=True) \
                 .order_by(Venda.data_venda.desc())
                
                vendas_periodo = query_vendas.all()
                total_vendido = sum(v.valor_total for v in vendas_periodo)
            except ValueError:
                flash('Formato de data inválido. Por favor, use AAAA-MM-DD.', 'danger')

    return render_template(
        'relatorios/vendas_periodo.html',
        vendas=vendas_periodo,
        total_vendido=total_vendido,
        data_inicio=data_inicio_str,
        data_fim=data_fim_str
    )