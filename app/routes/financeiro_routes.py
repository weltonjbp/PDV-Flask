from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models.financeiro import ContaReceber, ContaPagar
from app.models.cliente import Cliente
from app.models.fornecedor import Fornecedor
from datetime import datetime
from app.models.venda import Venda  # <-- LINHA ADICIONADA
from flask_login import login_required
from sqlalchemy import func
from app.models.empresa import Empresa
from sqlalchemy.orm import joinedload

financeiro_bp = Blueprint('financeiro_bp', __name__, template_folder='templates')

# --- ROTAS DE CONTAS A RECEBER ---

@financeiro_bp.route('/contas-a-receber', methods=['GET', 'POST'])
@login_required
def list_contas_receber():
    query = db.session.query(
        Cliente.id_cliente,
        Cliente.nome_razao,
        func.sum(ContaReceber.valor).label('total_devido'),
        func.count(ContaReceber.id_conta).label('parcelas_pendentes')
    ).join(ContaReceber, Cliente.id_cliente == ContaReceber.id_cliente)\
     .filter(ContaReceber.status.in_(['em aberto', 'atrasado']))\
     .group_by(Cliente.id_cliente, Cliente.nome_razao)

    termo_pesquisa = request.form.get('termo_pesquisa', '')
    if request.method == 'POST' and termo_pesquisa:
        query = query.filter(Cliente.nome_razao.ilike(f'%{termo_pesquisa}%'))
    
    dividas_por_cliente = query.order_by(Cliente.nome_razao).all()

    return render_template(
        'financeiro/contas_receber.html', 
        dividas=dividas_por_cliente,
        termo_pesquisa=termo_pesquisa
    )
    
    
@financeiro_bp.route('/contas-a-receber/buscar-por-codigo', methods=['POST'])
@login_required
def buscar_parcelas_por_codigo():
    codigo = request.form.get('codigo_venda')
    if not codigo:
        flash('Por favor, insira um código de venda.', 'warning')
        return redirect(url_for('financeiro_bp.list_contas_receber'))
    
    # Procura a venda pelo código de barras
    venda = Venda.query.filter_by(codigo_barras_venda=codigo).first()

    if not venda:
        flash(f'Nenhuma venda encontrada para o código "{codigo}".', 'danger')
        return redirect(url_for('financeiro_bp.list_contas_receber'))

    if not venda.id_cliente:
        flash('Esta venda não está associada a um cliente específico.', 'info')
        return redirect(url_for('financeiro_bp.list_contas_receber'))
        
    # Se encontrou, redireciona para a tela de detalhes, já com o filtro aplicado
    return redirect(url_for('financeiro_bp.detalhe_cliente_receber', cliente_id=venda.id_cliente, venda_id=venda.id_venda)) 
 
    
@financeiro_bp.route('/contas-a-receber/baixar/<int:id>', methods=['POST'])
def baixar_conta_receber(id):
    conta = ContaReceber.query.get_or_404(id)
    
    # A data do pagamento pode vir do formulário, se quisermos permitir datas retroativas.
    # Por simplicidade, usaremos a data atual.
    data_pagamento = datetime.utcnow()

    try:
        conta.status = 'pago'
        conta.data_pagamento = data_pagamento
        db.session.commit()
        flash(f'Pagamento da conta #{conta.id_conta} registrado com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao registrar pagamento: {e}', 'danger')

    return redirect(url_for('financeiro_bp.list_contas_receber'))


# Em Gmap Sistemas/app/routes/financeiro_routes.py

@financeiro_bp.route('/contas-a-receber/cliente/<int:cliente_id>', methods=['GET'])
@login_required
def detalhe_cliente_receber(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)
    hoje = datetime.utcnow().date()

    # Pega os filtros da URL (se existirem)
    data_inicio_str = request.args.get('data_inicio')
    data_fim_str = request.args.get('data_fim')
    venda_id_filtro = request.args.get('venda_id')

    # Query base: busca todas as contas pendentes para este cliente
    query_contas = ContaReceber.query.filter_by(id_cliente=cliente_id) \
                                     .filter(ContaReceber.status.in_(['em aberto', 'atrasado']))

    # Aplica os filtros, se fornecidos
    if data_inicio_str:
        data_inicio = datetime.strptime(data_inicio_str, '%Y-%m-%d').date()
        query_contas = query_contas.filter(ContaReceber.data_vencimento >= data_inicio)
    
    if data_fim_str:
        data_fim = datetime.strptime(data_fim_str, '%Y-%m-%d').date()
        query_contas = query_contas.filter(ContaReceber.data_vencimento <= data_fim)

    if venda_id_filtro:
        query_contas = query_contas.filter(ContaReceber.id_venda == venda_id_filtro)

    contas_filtradas = query_contas.order_by(ContaReceber.data_vencimento.asc()).all()
    
    # Agrupa as contas por venda
    vendas_com_dividas = {}
    for conta in contas_filtradas:
        if conta.id_venda not in vendas_com_dividas:
            vendas_com_dividas[conta.id_venda] = {
                'venda_info': conta.venda,
                'parcelas': []
            }
        vendas_com_dividas[conta.id_venda]['parcelas'].append(conta)

    # --- CORREÇÃO AQUI ---
    # Calcula o número total de parcelas de forma simples
    num_parcelas_filtradas = len(contas_filtradas)

    # Calcula os totais com base nas contas filtradas
    total_em_aberto = sum(c.valor for c in contas_filtradas)
    total_vencido = sum(c.valor for c in contas_filtradas if c.data_vencimento.date() < hoje)

    # Busca todas as vendas do cliente para popular o dropdown do filtro
    vendas_do_cliente = Venda.query.filter_by(id_cliente=cliente_id).order_by(Venda.data_venda.desc()).all()

    return render_template(
        'financeiro/detalhe_cliente.html',
        cliente=cliente,
        vendas_agrupadas=vendas_com_dividas,
        total_em_aberto=total_em_aberto,
        total_vencido=total_vencido,
        num_parcelas_filtradas=num_parcelas_filtradas, # <-- NOVA VARIÁVEL
        hoje=hoje,
        vendas_do_cliente=vendas_do_cliente,
        filtros_aplicados=request.args
    )
# No final de app/routes/financeiro_routes.py

@financeiro_bp.route('/contas-a-receber/baixar-multiplas', methods=['POST'])
@login_required
def baixar_contas_multiplas():
    conta_ids = request.form.getlist('conta_ids')
    cliente_id = None

    if not conta_ids:
        flash('Nenhuma parcela foi selecionada.', 'warning')
        return redirect(request.referrer) # Volta para a página anterior

    try:
        for conta_id in conta_ids:
            conta = ContaReceber.query.get(conta_id)
            if conta:
                if cliente_id is None: # Guarda o ID do primeiro cliente para o redirecionamento
                    cliente_id = conta.id_cliente
                
                conta.valor_pago = conta.valor # Baixa total
                conta.status = 'pago'
                conta.data_pagamento = datetime.utcnow()
        
        db.session.commit()
        flash(f'{len(conta_ids)} parcela(s) baixada(s) com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Ocorreu um erro ao dar baixa nas parcelas: {e}', 'danger')

    if cliente_id:
        return redirect(url_for('financeiro_bp.detalhe_cliente_receber', cliente_id=cliente_id))
    else:
        return redirect(url_for('financeiro_bp.list_contas_receber'))
    
    
# No final de app/routes/financeiro_routes.py

@financeiro_bp.route('/contas-a-receber/pagamento-detalhado', methods=['POST'])
@login_required
def pagamento_detalhado():
    id_conta = request.form.get('id_conta')
    valor_pago_str = request.form.get('valor_pago')
    
    if not id_conta or not valor_pago_str:
        flash('Dados de pagamento inválidos.', 'danger')
        return redirect(request.referrer)

    conta = ContaReceber.query.get_or_404(id_conta)
    valor_pago_agora = float(valor_pago_str)
    
    try:
        # Atualiza o valor total pago na parcela
        conta.valor_pago = (conta.valor_pago or 0) + valor_pago_agora
        
        # Verifica se a conta foi totalmente paga
        # Usamos uma pequena tolerância para problemas de arredondamento
        if conta.valor_pago >= (conta.valor - 0.01):
            conta.status = 'pago'
            conta.valor_pago = conta.valor # Garante que o valor pago não ultrapasse o valor da conta
        
        conta.data_pagamento = datetime.utcnow() # Atualiza a data do último pagamento
        
        db.session.commit()
        flash(f'Pagamento de R$ {valor_pago_agora:.2f} registado com sucesso para a conta #{conta.id_conta}!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao registar pagamento: {e}', 'danger')

    return redirect(url_for('financeiro_bp.detalhe_cliente_receber', cliente_id=conta.id_cliente))
    

@financeiro_bp.route('/contas-a-pagar')
def list_contas_pagar():
    # Buscamos todas as contas em aberto ou atrasadas, ordenadas por vencimento
    contas = ContaPagar.query.filter(ContaPagar.status.in_(['em aberto', 'atrasado'])) \
                             .join(Fornecedor) \
                             .order_by(ContaPagar.data_vencimento.asc()).all()
    return render_template('financeiro/contas_pagar.html', contas=contas)

@financeiro_bp.route('/contas-a-pagar/baixar/<int:id>', methods=['POST'])
def baixar_conta_pagar(id):
    conta = ContaPagar.query.get_or_404(id)
    
    # Simplesmente usamos a data e hora atuais para o pagamento
    data_pagamento = datetime.utcnow()

    try:
        conta.status = 'pago'
        conta.data_pagamento = data_pagamento
        db.session.commit()
        flash(f'Pagamento da conta #{conta.id_conta} para {conta.fornecedor.nome_razao} registado com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao registar pagamento: {e}', 'danger')

    return redirect(url_for('financeiro_bp.list_contas_pagar'))


@financeiro_bp.route('/contas-a-receber/gerar-carne', methods=['POST'])
@login_required
def gerar_carne():
    conta_ids = request.form.getlist('conta_ids')
    if not conta_ids:
        flash('Nenhuma parcela foi selecionada.', 'warning')
        return redirect(request.referrer)

    # CORREÇÃO: Adiciona o joinedload para a venda
    contas = ContaReceber.query.filter(ContaReceber.id_conta.in_(conta_ids))\
                               .options(joinedload(ContaReceber.cliente), joinedload(ContaReceber.venda))\
                               .order_by(ContaReceber.data_vencimento.asc()).all()

    if not contas:
        flash('Nenhuma conta encontrada para os IDs selecionados.', 'danger')
        return redirect(request.referrer)
    
    empresa = Empresa.query.first()
    cliente = contas[0].cliente

    return render_template(
        'financeiro/carne.html',
        contas=contas,
        cliente=cliente,
        empresa=empresa,
        total_parcelas=len(contas)
    )