from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from app import db
from app.models.empresa import Empresa
from flask_login import login_required
import os
from werkzeug.utils import secure_filename

empresa_bp = Blueprint('empresa_bp', __name__, template_folder='templates')

@empresa_bp.route('/', methods=['GET', 'POST'])
@login_required
def perfil():
    # Usamos .first() porque só haverá uma empresa no sistema
    empresa = Empresa.query.first()

    if request.method == 'POST':
        # Se não existir uma empresa, cria uma nova instância
        if not empresa:
            empresa = Empresa(id=1) # Garante que sempre tenha o ID 1
            db.session.add(empresa)

        # Atualiza os dados com as informações do formulário
        empresa.razao_social = request.form.get('razao_social')
        empresa.nome_fantasia = request.form.get('nome_fantasia')
        empresa.cnpj = request.form.get('cnpj')
        empresa.endereco = request.form.get('endereco')
        empresa.telefone = request.form.get('telefone')
        empresa.email = request.form.get('email')

        # Lógica para upload do logo
        logo_file = request.files.get('logo')
        if logo_file and logo_file.filename != '':
            if logo_file.filename is not None:
                filename = secure_filename(logo_file.filename)
                upload_path = os.path.join(current_app.root_path, 'static/uploads')
                
                # Cria a pasta de uploads se não existir
                os.makedirs(upload_path, exist_ok=True)
                
                logo_file.save(os.path.join(upload_path, filename))
                empresa.logo_path = filename # Salva apenas o nome do arquivo no banco

        try:
            db.session.commit()
            flash('Dados da empresa atualizados com sucesso!', 'success')
            return redirect(url_for('empresa_bp.perfil'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar os dados: {e}', 'danger')

    # Se não houver empresa no GET, passa um objeto vazio para o template
    if not empresa:
        empresa = {}

    return render_template('empresa/perfil.html', title='Perfil da Empresa', empresa=empresa)