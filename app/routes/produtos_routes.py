from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models.produto import Produto
from app.models.fornecedor import Fornecedor

produtos_bp = Blueprint(
    'produtos_bp', __name__,
    template_folder='templates',
    static_folder='static'
)

# --- CONFIGURAÇÃO PARA OS TEMPLATES GENÉRICOS ---

FORM_CONFIG = [
    # Linha 1: Descrição e Código de Barras
    [
        {'name': 'descricao', 'label': 'Descrição do Produto', 'required': True},
        {'name': 'codigo_barras', 'label': 'Código de Barras'}
    ],
    # Linha 2: Custo e Venda
    [
        {'name': 'preco_custo', 'label': 'Preço de Custo', 'type': 'number', 'step': '0.01', 'required': True},
        {'name': 'preco_venda', 'label': 'Preço de Venda', 'type': 'number', 'step': '0.01', 'required': True}
    ],
    # Linha 3: Estoque Atual e Mínimo
    [
        {'name': 'estoque_atual', 'label': 'Estoque Atual', 'type': 'number', 'step': '1', 'required': True},
        {'name': 'estoque_minimo', 'label': 'Estoque Mínimo', 'type': 'number', 'step': '1', 'required': True}
    ],
    # Linha 4: Fornecedor (campo único)
    [
    {
        'name': 'id_fornecedor',
        'label': 'Fornecedor',
        'type': 'select',
        'placeholder': 'Nenhum',
        'option_value': 'id_fornecedor',
        'option_display': 'nome_razao'
    }]
]

    


TABLE_HEADERS = [
    {'key': 'id_produto', 'label': 'ID'},
    {'key': 'descricao', 'label': 'Descrição'},
    {'key': 'preco_venda', 'label': 'Preço Venda'},
    {'key': 'estoque_atual', 'label': 'Estoque'}
]

# --- ROTAS ---

@produtos_bp.route('/')
def list_produtos():
    produtos = Produto.query.all()
    return render_template(
        'produtos/list.html',
        items=produtos,
        headers=TABLE_HEADERS,
        title='Produtos',
        add_url='produtos_bp.add_produto',
        edit_url='produtos_bp.edit_produto',
        delete_url='produtos_bp.delete_produto',
        primary_key='id_produto'
    )

@produtos_bp.route('/add', methods=['GET', 'POST'])
def add_produto():
    if request.method == 'POST':
        # A lógica de salvar permanece a mesma
        id_fornecedor = request.form.get('id_fornecedor')
        novo_produto = Produto(
            descricao=request.form['descricao'],
            codigo_barras=request.form['codigo_barras'],
            preco_venda=float(request.form['preco_venda']),
            preco_custo=float(request.form['preco_custo']),
            estoque_atual=float(request.form['estoque_atual']),
            estoque_minimo=float(request.form['estoque_minimo']),
            id_fornecedor=id_fornecedor if id_fornecedor else None
        )
        try:
            db.session.add(novo_produto)
            db.session.commit()
            flash('Produto adicionado com sucesso!', 'success')
            return redirect(url_for('produtos_bp.list_produtos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao adicionar produto: {e}', 'danger')

    fornecedores = Fornecedor.query.all()
    return render_template(
        'shared/form.html',
        title='Adicionar Produto',
        form_config=FORM_CONFIG,
        item=None,
        select_options=fornecedores, # Passa as opções para o select
        cancel_url=url_for('produtos_bp.list_produtos')
    )
@produtos_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_produto(id):
    produto = Produto.query.get_or_404(id)
    if request.method == 'POST':
        id_fornecedor = request.form.get('id_fornecedor')
        produto.descricao = request.form['descricao']
        produto.codigo_barras = request.form['codigo_barras']
        produto.preco_venda = float(request.form['preco_venda'])
        produto.preco_custo = float(request.form['preco_custo'])
        produto.estoque_atual = float(request.form['estoque_atual'])
        produto.estoque_minimo = float(request.form['estoque_minimo'])
        produto.id_fornecedor = id_fornecedor if id_fornecedor else None
        try:
            db.session.commit()
            flash('Produto atualizado com sucesso!', 'success')
            return redirect(url_for('produtos_bp.list_produtos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar produto: {e}', 'danger')

    fornecedores = Fornecedor.query.all()
    return render_template(
        'shared/form.html',
        title='Editar Produto',
        form_config=FORM_CONFIG,
        item=produto,
        select_options=fornecedores, # Passa as opções para o select
        cancel_url=url_for('produtos_bp.list_produtos')
    )
@produtos_bp.route('/delete/<int:id>', methods=['POST'])
def delete_produto(id):
    produto = Produto.query.get_or_404(id)
    try:
        db.session.delete(produto)
        db.session.commit()
        flash('Produto apagado com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao apagar produto: {e}', 'danger')
    return redirect(url_for('produtos_bp.list_produtos'))