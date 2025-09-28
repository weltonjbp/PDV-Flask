from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import db
from app.models.compra import Compra, ItemCompra
from app.models.fornecedor import Fornecedor
from app.models.produto import Produto
from datetime import datetime
from app.models.estoque import MovimentacaoEstoque
from app.models.financeiro import ContaPagar
from sqlalchemy import or_ # 1. Importar a função 'or_'
from flask_login import login_required

compras_bp = Blueprint('compras_bp', __name__, template_folder='templates')

@compras_bp.route('/')
@login_required
def list_compras():
    compras = Compra.query.join(Fornecedor).order_by(Compra.data_compra.desc()).all()
    return render_template('compras/list.html', compras=compras)

@compras_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_compra():
    if request.method == 'POST':
        id_fornecedor = request.form.get('id_fornecedor')
        data_compra_str = request.form.get('data_compra')
        status_pagamento = request.form.get('status')
        produtos_ids = request.form.getlist('produto_id[]')
        quantidades = request.form.getlist('quantidade[]')
        precos_custo = request.form.getlist('preco_custo[]')

        if not all([id_fornecedor, data_compra_str, produtos_ids]):
            flash('Dados da compra incompletos.', 'danger')
            return redirect(url_for('compras_bp.add_compra'))

        try:
            total_compra = 0
            for i in range(len(produtos_ids)):
                total_compra += float(quantidades[i]) * float(precos_custo[i])
            data_compra = datetime.strptime(data_compra_str, '%Y-%m-%d')
            nova_compra = Compra(
                id_fornecedor=id_fornecedor,
                data_compra=data_compra,
                valor_total=total_compra,
                status=status_pagamento
            )
            db.session.add(nova_compra)
            db.session.flush() 

            for i in range(len(produtos_ids)):
                produto_id = int(produtos_ids[i])
                quantidade = float(quantidades[i])
                preco_custo = float(precos_custo[i])
                novo_item = ItemCompra(
                    id_compra=nova_compra.id_compra,
                    id_produto=produto_id,
                    quantidade=quantidade,
                    preco_unitario=preco_custo
                )
                db.session.add(novo_item)
                produto = Produto.query.get(produto_id)
                if produto:
                    produto.estoque_atual += quantidade
                    produto.preco_custo = preco_custo 
                mov_estoque = MovimentacaoEstoque(
                    id_produto=produto_id,
                    tipo='entrada',
                    quantidade=quantidade,
                    origem=f'Compra ID: {nova_compra.id_compra}',
                    id_ref=nova_compra.id_compra
                )
                db.session.add(mov_estoque)

            if status_pagamento == 'em aberto':
                from datetime import timedelta
                data_vencimento = data_compra + timedelta(days=30)
                nova_conta_pagar = ContaPagar(
                    id_compra=nova_compra.id_compra,
                    id_fornecedor=id_fornecedor,
                    valor=total_compra,
                    data_vencimento=data_vencimento,
                    status='em aberto'
                )
                db.session.add(nova_conta_pagar)

            db.session.commit()
            flash('Compra registrada com sucesso!', 'success')
            return redirect(url_for('compras_bp.list_compras'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao registrar compra: {e}', 'danger')
            fornecedores = Fornecedor.query.all()
            now = datetime.utcnow()
            return render_template(
                'compras/form.html', 
                title='Registar Nova Compra', 
                fornecedores=fornecedores, 
                now=now
            )
            
    fornecedores = Fornecedor.query.all()
    now = datetime.utcnow()
    return render_template(
        'compras/form.html', 
        title='Registar Nova Compra', 
        fornecedores=fornecedores, 
        now=now
    )

@compras_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_compra(id):
    compra = Compra.query.get_or_404(id)
    try:
        ItemCompra.query.filter_by(id_compra=id).delete()
        db.session.delete(compra)
        db.session.commit()
        flash('Compra deletada com sucesso! (Estoque não foi estornado)', 'warning')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao deletar compra: {e}', 'danger')
    return redirect(url_for('compras_bp.list_compras'))


# --- ROTA DA API (COM A CORREÇÃO) ---
@compras_bp.route('/api/search-produtos')
@login_required
def search_produtos():
    search_term = request.args.get('q', '', type=str)
    if len(search_term) < 2:
        return jsonify([])

    # 2. Modificar a query para procurar em ambos os campos
    produtos_encontrados = Produto.query.filter(
        or_(
            Produto.descricao.ilike(f'%{search_term}%'),
            Produto.codigo_barras.ilike(f'%{search_term}%')
        )
    ).limit(10).all()

    resultados = [
        {
            'id': produto.id_produto,
            'text': f"{produto.descricao} ({produto.codigo_barras or 'Sem código'})", # Mostra ambos
            'custo': produto.preco_custo
        } 
        for produto in produtos_encontrados
    ]

    return jsonify(resultados)