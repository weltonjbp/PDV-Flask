# app/utils/decorators.py
from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user

def role_required(role_name):
    """
    Decorador que restringe o acesso a uma rota a utilizadores com uma função específica.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Se o utilizador não estiver autenticado, o @login_required já tratará disso.
            # Se a função do utilizador não for a necessária, negamos o acesso.
            if current_user.role != role_name:
                flash(f'Acesso negado. É necessária a permissão de "{role_name}".', 'danger')
                return redirect(url_for('dashboard_bp.index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator