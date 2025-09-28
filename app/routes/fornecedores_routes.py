from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models.fornecedor import Fornecedor

fornecedores_bp = Blueprint('fornecedores_bp', __name__, template_folder='templates')

# --- CONFIGURAÇÃO PARA OS TEMPLATES GENÉRICOS ---

FORM_CONFIG = [
    # Linha 1: Nome e CNPJ
    [
        {'name': 'nome_razao', 'label': 'Nome / Razão Social', 'required': True},
        {'name': 'cnpj', 'label': 'CNPJ'}
    ],
    # Linha 2: Telefone e Email
    [
        {'name': 'telefone', 'label': 'Telefone'},
        {'name': 'email', 'label': 'Email', 'type': 'email'}
    ],
    # Linha 3: Endereço
    [
    {'name': 'endereco', 'label': 'Endereço'}
    ]    
]

TABLE_HEADERS = [
    {'key': 'id_fornecedor', 'label': 'ID'},
    {'key': 'nome_razao', 'label': 'Nome'},
    {'key': 'cnpj', 'label': 'CNPJ'},
    {'key': 'email', 'label': 'Email'},
    {'key': 'telefone', 'label': 'Telefone'}
   

]

# --- ROTAS ---

@fornecedores_bp.route('/')
def list_fornecedores():
    fornecedores = Fornecedor.query.all()
    return render_template(
        'fornecedores/list.html',
        items=fornecedores,
        headers=TABLE_HEADERS,
        title='Fornecedores',
        add_url='fornecedores_bp.add_fornecedor',
        edit_url='fornecedores_bp.edit_fornecedor',
        delete_url='fornecedores_bp.delete_fornecedor',
        primary_key='id_fornecedor'
    )

@fornecedores_bp.route('/add', methods=['GET', 'POST'])
def add_fornecedor():
    if request.method == 'POST':
        novo_fornecedor = Fornecedor(
            nome_razao=request.form['nome_razao'],
            cnpj=request.form['cnpj'],
            email=request.form['email'],
            telefone=request.form['telefone'],
            endereco=request.form['endereco']
        )
        try:
            db.session.add(novo_fornecedor)
            db.session.commit()
            flash('Fornecedor adicionado com sucesso!', 'success')
            return redirect(url_for('fornecedores_bp.list_fornecedores'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao adicionar fornecedor: {e}', 'danger')

    return render_template(
        'shared/form.html',
        title='Adicionar Fornecedor',
        form_config=FORM_CONFIG,
        item=None,
        cancel_url=url_for('fornecedores_bp.list_fornecedores')
    )
@fornecedores_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_fornecedor(id):
    fornecedor = Fornecedor.query.get_or_404(id)
    if request.method == 'POST':
        fornecedor.nome_razao = request.form['nome_razao']
        fornecedor.cnpj = request.form['cnpj']
        fornecedor.email = request.form['email']
        fornecedor.telefone = request.form['telefone']
        fornecedor.endereco = request.form['endereco']
        try:
            db.session.commit()
            flash('Fornecedor atualizado com sucesso!', 'success')
            return redirect(url_for('fornecedores_bp.list_fornecedores'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar fornecedor: {e}', 'danger')
            
    return render_template(
        'shared/form.html',
        title='Editar Fornecedor',
        form_config=FORM_CONFIG,
        item=fornecedor,
        cancel_url=url_for('fornecedores_bp.list_fornecedores')
    )
@fornecedores_bp.route('/delete/<int:id>', methods=['POST'])
def delete_fornecedor(id):
    fornecedor = Fornecedor.query.get_or_404(id)
    try:
        db.session.delete(fornecedor)
        db.session.commit()
        flash('Fornecedor apagado com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao apagar fornecedor: {e}', 'danger')
        
    return redirect(url_for('fornecedores_bp.list_fornecedores'))