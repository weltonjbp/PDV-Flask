# Gmap Sistemas/app/routes/vendas_routes.py

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required
from app import db
from app.models.venda import Venda, ItemVenda
from app.models.cliente import Cliente
from app.models.produto import Produto
from app.models.caixa import Caixa
from app.models.estoque import MovimentacaoEstoque
from app.models.financeiro import ContaReceber
from app.models.pagamento import Pagamento
from datetime import datetime, timedelta
from sqlalchemy import or_
from app.models.empresa import Empresa

vendas_bp = Blueprint('vendas_bp', __name__, template_folder='templates')

@vendas_bp.route('/')
def list_vendas():
    vendas = Venda.query.join(Cliente, Venda.id_cliente == Cliente.id_cliente, isouter=True).order_by(Venda.data_venda.desc()).all()
    return render_template('vendas/list.html', vendas=vendas)

@vendas_bp.route('/pdv', methods=['GET', 'POST'])
@login_required
def pdv():
    caixa_aberto = Caixa.query.filter_by(status='aberto').first()
    if not caixa_aberto:
        flash('Nenhum caixa aberto. Por favor, abra um caixa para iniciar as vendas.', 'warning')
        return redirect(url_for('caixa_bp.list_caixas'))

    if request.method == 'POST':
        def render_pdv_with_error(error_message):
            flash(error_message, 'danger')
            clientes = Cliente.query.all()
            
            itens_no_carrinho = []
            produtos_ids = request.form.getlist('produto_id[]')
            quantidades = request.form.getlist('quantidade[]')
            precos_unitarios = request.form.getlist('preco_unitario[]')
            
            for i in range(len(produtos_ids)):
                produto = Produto.query.get(int(produtos_ids[i]))
                if produto:
                    itens_no_carrinho.append({
                        'id': produto.id_produto,
                        'text': f"{produto.descricao} ({produto.codigo_barras or 'Sem código'})",
                        'preco': float(precos_unitarios[i]),
                        'quantidade': float(quantidades[i]),
                        'estoque': produto.estoque_atual
                    })

            pagamentos_tentados = []
            formas_pagamento = request.form.getlist('forma_pagamento[]')
            valores_pagos = request.form.getlist('valor_pago[]')
            for i in range(len(formas_pagamento)):
                pagamentos_tentados.append({
                    'forma': formas_pagamento[i],
                    'valor': float(valores_pagos[i] or 0)
                })

            return render_template(
                'vendas/pdv.html',
                title='PDV - Ponto de Venda',
                caixa=caixa_aberto,
                clientes=clientes,
                itens_no_carrinho=itens_no_carrinho,
                pagamentos_tentados=pagamentos_tentados,
                submitted_data=request.form
            )

        try:
            id_cliente = request.form.get('id_cliente') or None
            produtos_ids = request.form.getlist('produto_id[]')
            quantidades = request.form.getlist('quantidade[]')
            precos_unitarios = request.form.getlist('preco_unitario[]')
            acrescimo = float(request.form.get('acrescimo', 0.0) or 0.0)
            desconto = float(request.form.get('desconto', 0.0) or 0.0)
            formas_pagamento = request.form.getlist('forma_pagamento[]')
            valores_pagos = request.form.getlist('valor_pago[]')

            if not formas_pagamento or not produtos_ids:
                return render_pdv_with_error('Adicione produtos e pelo menos uma forma de pagamento.')

            if 'A Prazo' in formas_pagamento and not id_cliente:
                return render_pdv_with_error('Selecione um cliente para realizar uma venda a prazo.')

            valor_subtotal_venda = 0
            itens_para_salvar = []
            for i in range(len(produtos_ids)):
                produto = Produto.query.get(int(produtos_ids[i]))
                quantidade_vendida = float(quantidades[i])
                preco_vendido = float(precos_unitarios[i])

                if not produto or produto.estoque_atual < quantidade_vendida:
                    return render_pdv_with_error(f'Estoque insuficiente para o produto: {produto.descricao if produto else "Desconhecido"}.')

                subtotal = quantidade_vendida * preco_vendido
                valor_subtotal_venda += subtotal
                itens_para_salvar.append({
                    'produto': produto, 'quantidade': quantidade_vendida,
                    'preco_unitario': preco_vendido, 'subtotal': subtotal
                })

            valor_total_final = valor_subtotal_venda + acrescimo - desconto
            total_recebido = sum(float(v) for v in valores_pagos if v)

            if 'A Prazo' not in formas_pagamento and total_recebido < valor_total_final:
                return render_pdv_with_error('Valor recebido insuficiente para concluir a venda.')

            troco = total_recebido - valor_total_final if total_recebido > valor_total_final else 0.0

              # --- A LÓGICA DE SALVAR A VENDA (COM A ADIÇÃO DO BARCODE) ---
            nova_venda = Venda(id_caixa=caixa_aberto.id_caixa, id_cliente=id_cliente, valor_subtotal=valor_subtotal_venda, acrescimo=acrescimo, desconto=desconto, valor_total=valor_total_final, valor_recebido=total_recebido, troco=troco, status='concluída')
            db.session.add(nova_venda)
            for i in range(len(formas_pagamento)):
                if formas_pagamento[i] and float(valores_pagos[i]) > 0:
                    db.session.add(Pagamento(venda=nova_venda, forma=formas_pagamento[i], valor=float(valores_pagos[i])))
            
            db.session.flush() # Essencial para que nova_venda.id_venda seja gerado

            # --- GERAÇÃO DO CÓDIGO DE BARRAS DA VENDA ---
            cliente_obj = Cliente.query.get(id_cliente) if id_cliente else None
            cpf_part = (cliente_obj.cpf_cnpj or '0000')[:4]
            data_part = nova_venda.data_venda.strftime('%d%m%y') # Formato DDMMAA
            
            # Formato: IDCLIENTE-IDVENDA-CPF4DIG-DATA
            codigo_gerado = f"{id_cliente or 0}-{nova_venda.id_venda}-{cpf_part}-{data_part}"
            nova_venda.codigo_barras_venda = codigo_gerado
            for item in itens_para_salvar:
                produto = item['produto']
                db.session.add(ItemVenda(id_venda=nova_venda.id_venda, id_produto=produto.id_produto, quantidade=item['quantidade'], preco_unitario=item['preco_unitario'], subtotal=item['subtotal']))
                produto.estoque_atual -= item['quantidade']
                db.session.add(MovimentacaoEstoque(id_produto=produto.id_produto, tipo='saida', quantidade=item['quantidade'], origem=f'Venda ID: {nova_venda.id_venda}', id_ref=nova_venda.id_venda))
            
            if 'A Prazo' in formas_pagamento and id_cliente:
                parcelas_valores = request.form.getlist('parcela_valor[]')
                parcelas_vencimentos = request.form.getlist('parcela_vencimento[]')

                if parcelas_valores and parcelas_vencimentos:
                    for i in range(len(parcelas_valores)):
                        db.session.add(ContaReceber(
                            id_venda=nova_venda.id_venda,
                            id_cliente=id_cliente,
                            valor=float(parcelas_valores[i]),
                            data_vencimento=datetime.strptime(parcelas_vencimentos[i], '%Y-%m-%d'),
                            status='em aberto'
                        ))
                else:
                    db.session.rollback()
                    return render_pdv_with_error('Venda a prazo iniciada, mas os detalhes do parcelamento não foram confirmados. Tente novamente.')

            db.session.commit()
            flash('Venda finalizada com sucesso!', 'success')
            return redirect(url_for('vendas_bp.pdv', last_venda_id=nova_venda.id_venda))

        except Exception as e:
            db.session.rollback()
            import traceback; traceback.print_exc()
            return render_pdv_with_error(f'Erro inesperado ao finalizar a venda: {str(e)}')

    clientes = Cliente.query.all()
    return render_template(
        'vendas/pdv.html', 
        title='PDV - Ponto de Venda', 
        clientes=clientes, 
        caixa=caixa_aberto,
        itens_no_carrinho=[],
        pagamentos_tentados=[],
        submitted_data={}
    )

@vendas_bp.route('/api/search-produtos-venda')
def search_produtos_venda():
    search_term = request.args.get('q', '', type=str)
    if len(search_term) < 2: return jsonify([])
    produtos_encontrados = Produto.query.filter(or_(Produto.descricao.ilike(f'%{search_term}%'), Produto.codigo_barras.ilike(f'%{search_term}%'))).limit(10).all()
    return jsonify([{'id': p.id_produto, 'text': f"{p.descricao} ({p.codigo_barras or 'Sem código'})", 'preco': p.preco_venda, 'estoque': p.estoque_atual} for p in produtos_encontrados])

@vendas_bp.route('/cupom/<int:venda_id>')
@login_required
def cupom_venda(venda_id):
    venda = Venda.query.get_or_404(venda_id)
    empresa = Empresa.query.first() or {'nome_fantasia': 'NOME DA EMPRESA', 'endereco': 'Endereço não cadastrado', 'cnpj': 'CNPJ não cadastrado'}
    parcelas = ContaReceber.query.filter_by(id_venda=venda.id_venda).order_by(ContaReceber.data_vencimento.asc()).all()
    return render_template('vendas/cupom.html', venda=venda, empresa=empresa, parcelas=parcelas)

@vendas_bp.route('/api/produto-por-codigo/<string:codigo>')
@login_required
def get_produto_por_codigo(codigo):
    produto = Produto.query.filter_by(codigo_barras=codigo).first()
    if produto:
        return jsonify({'id': produto.id_produto, 'text': f"{produto.descricao} ({produto.codigo_barras or 'Sem código'})", 'preco': produto.preco_venda, 'estoque': produto.estoque_atual})
    return jsonify({'error': 'Produto não encontrado'}), 404