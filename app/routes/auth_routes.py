# app/routes/auth_routes.py
from flask import Blueprint, render_template, redirect, url_for, flash, request
from app import db, login_manager
from app.models.utilizador import Utilizador
from flask_login import login_user, logout_user, login_required, current_user

auth_bp = Blueprint('auth_bp', __name__, template_folder='templates')

# Função que o Flask-Login usa para carregar um utilizador a partir da sessão
@login_manager.user_loader
def load_user(user_id):
    return Utilizador.query.get(int(user_id))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard_bp.index'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        utilizador = Utilizador.query.filter_by(username=username).first()

        if utilizador and utilizador.check_password(password):
            login_user(utilizador)
            return redirect(url_for('dashboard_bp.index'))
        else:
            flash('Nome de utilizador ou palavra-passe inválidos.', 'danger')

    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sessão terminada com sucesso.', 'success')
    return redirect(url_for('auth_bp.login'))

# Rota de registo (apenas para o primeiro utilizador, por exemplo)
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    # Descomente esta linha se quiser que o registo só funcione se não houver utilizadores
    # if Utilizador.query.first() is not None:
    #     flash('Registo desativado.', 'warning')
    #     return redirect(url_for('auth_bp.login'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        utilizador_existente = Utilizador.query.filter_by(username=username).first()
        if utilizador_existente:
            flash('Este nome de utilizador já existe.', 'danger')
            return redirect(url_for('auth_bp.register'))

        novo_utilizador = Utilizador(username=username)
        novo_utilizador.set_password(password)
        db.session.add(novo_utilizador)
        db.session.commit()

        flash('Registo efetuado com sucesso! Por favor, faça login.', 'success')
        return redirect(url_for('auth_bp.login'))

    return render_template('auth/register.html')