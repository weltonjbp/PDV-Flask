# Gmap Sistemas/app/routes/clientes_routes.py

from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models.cliente import Cliente
from datetime import datetime

clientes_bp = Blueprint(
    'clientes_bp', __name__,
    template_folder='templates',
    static_folder='static'
)

# FORM_CONFIG ATUALIZADO
FORM_CONFIG = [
    [
        {'name': 'nome_razao', 'label': 'Nome Completo', 'required': True},
        {'name': 'cpf_cnpj', 'label': 'CPF/CNPJ'}
    ],
    [
        {'name': 'telefone', 'label': 'Telefone'},
        {'name': 'data_nascimento', 'label': 'Data de Nascimento', 'type': 'date'}
    ],
    [
        {'name': 'email', 'label': 'Email', 'type': 'email'}
    ],
    [
        {'name': 'endereco', 'label': 'Endereço'}
    ]
]

TABLE_HEADERS = [
    {'key': 'id_cliente', 'label': 'ID'},
    {'key': 'nome_razao', 'label': 'Nome'},
    {'key': 'email', 'label': 'Email'},
    {'key': 'telefone', 'label': 'Telefone'}
]

@clientes_bp.route('/')
def list_clientes():
    clientes = Cliente.query.all()
    return render_template(
        'clientes/list.html', 
        items=clientes, 
        headers=TABLE_HEADERS,
        title='Clientes',
        add_url='clientes_bp.add_cliente',
        edit_url='clientes_bp.edit_cliente',
        delete_url='clientes_bp.delete_cliente',
        primary_key='id_cliente'
    )

@clientes_bp.route('/add', methods=['GET', 'POST'])
def add_cliente():
    if request.method == 'POST':
        data_nasc_str = request.form.get('data_nascimento')
        data_nascimento = datetime.strptime(data_nasc_str, '%Y-%m-%d').date() if data_nasc_str else None

        novo_cliente = Cliente(
            nome_razao=request.form['nome_razao'],
            cpf_cnpj=request.form['cpf_cnpj'],
            telefone=request.form['telefone'],
            email=request.form['email'],
            endereco=request.form['endereco'],
            data_nascimento=data_nascimento
        )
        try:
            db.session.add(novo_cliente)
            db.session.commit()
            flash('Cliente adicionado com sucesso!', 'success')
            return redirect(url_for('clientes_bp.list_clientes'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao adicionar cliente: {e}', 'danger')

    return render_template(
        'shared/form.html',
        title='Adicionar Cliente',
        form_config=FORM_CONFIG,
        item=None,
        cancel_url=url_for('clientes_bp.list_clientes')
    )

@clientes_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_cliente(id):
    cliente = Cliente.query.get_or_404(id)
    if request.method == 'POST':
        data_nasc_str = request.form.get('data_nascimento')
        
        cliente.nome_razao = request.form['nome_razao']
        cliente.cpf_cnpj = request.form['cpf_cnpj']
        cliente.telefone = request.form['telefone']
        cliente.email = request.form['email']
        cliente.endereco = request.form['endereco']
        cliente.data_nascimento = datetime.strptime(data_nasc_str, '%Y-%m-%d').date() if data_nasc_str else None
        
        try:
            db.session.commit()
            flash('Cliente atualizado com sucesso!', 'success')
            return redirect(url_for('clientes_bp.list_clientes'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar cliente: {e}', 'danger')

    # Para o valor ser exibido corretamente no formulário de edição
    if cliente.data_nascimento:
        cliente.data_nascimento = cliente.data_nascimento.strftime('%Y-%m-%d')

    return render_template(
        'shared/form.html',
        title='Editar Cliente',
        form_config=FORM_CONFIG,
        item=cliente,
        cancel_url=url_for('clientes_bp.list_clientes')
    )

@clientes_bp.route('/delete/<int:id>', methods=['POST'])
def delete_cliente(id):
    cliente = Cliente.query.get_or_404(id)
    try:
        db.session.delete(cliente)
        db.session.commit()
        flash('Cliente apagado com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao apagar cliente: {e}', 'danger')
    return redirect(url_for('clientes_bp.list_clientes'))