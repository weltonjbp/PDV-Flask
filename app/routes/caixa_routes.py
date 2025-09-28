from flask import Blueprint, render_template, request, redirect, url_for, flash, Response
from app.utils.pdf_utils import gerar_pdf_fechamento
from flask_login import login_required, current_user
from app import db
from app.models.caixa import Caixa
from app.models.venda import Venda
from app.models.sangria import Sangria
from app.models.pagamento import Pagamento # <-- ADICIONADO
from datetime import datetime
from sqlalchemy import func

caixa_bp = Blueprint('caixa_bp', __name__, template_folder='templates')

@caixa_bp.route('/')
@login_required
def list_caixas():
    caixas = Caixa.query.order_by(Caixa.data_abertura.desc()).all()
    caixa_aberto_existe = Caixa.query.filter_by(status='aberto').first()
    return render_template('caixa/list.html', caixas=caixas, caixa_aberto_existe=caixa_aberto_existe)

@caixa_bp.route('/abrir', methods=['GET', 'POST'])
@login_required
def abrir_caixa():
    if Caixa.query.filter_by(status='aberto').first():
        flash('Já existe um caixa aberto. Feche-o antes de abrir um novo.', 'warning')
        return redirect(url_for('caixa_bp.list_caixas'))

    if request.method == 'POST':
        saldo_inicial = float(request.form.get('saldo_inicial', 0))
        
        novo_caixa = Caixa(
            saldo_inicial=saldo_inicial,
            status='aberto',
            data_abertura=datetime.utcnow(),
            id_usuario=current_user.id
        )
        try:
            db.session.add(novo_caixa)
            db.session.commit()
            flash('Caixa aberto com sucesso!', 'success')
            return redirect(url_for('caixa_bp.list_caixas'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao abrir o caixa: {e}', 'danger')

    return render_template('caixa/form_abertura.html', title='Abrir Novo Caixa')

@caixa_bp.route('/sangria', methods=['POST'])
@login_required
def adicionar_sangria():
    caixa_aberto = Caixa.query.filter_by(status='aberto').first()
    if not caixa_aberto:
        flash('Nenhum caixa aberto para realizar a sangria.', 'warning')
        return redirect(url_for('caixa_bp.list_caixas'))

    valor = float(request.form.get('valor_sangria'))
    motivo = request.form.get('motivo_sangria')

    if not valor or valor <= 0:
        flash('O valor da sangria deve ser maior que zero.', 'danger')
        return redirect(url_for('caixa_bp.list_caixas'))

    try:
        nova_sangria = Sangria(id_caixa=caixa_aberto.id_caixa, valor=valor, motivo=motivo)
        db.session.add(nova_sangria)
        db.session.commit()
        flash('Sangria registrada com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao registrar sangria: {e}', 'danger')
    
    return redirect(url_for('caixa_bp.list_caixas'))

@caixa_bp.route('/fechar/<int:id>', methods=['POST'])
@login_required
def fechar_caixa(id):
    caixa = Caixa.query.get_or_404(id)
    if caixa.status == 'fechado':
        flash('Este caixa já está fechado.', 'info')
        return redirect(url_for('caixa_bp.list_caixas'))

    try:
        total_vendas = db.session.query(func.sum(Venda.valor_total)).filter(Venda.id_caixa == id).scalar() or 0.0
        total_sangrias = db.session.query(func.sum(Sangria.valor)).filter(Sangria.id_caixa == id).scalar() or 0.0
        saldo_final_calculado = (caixa.saldo_inicial + total_vendas) - total_sangrias

        caixa.data_fechamento = datetime.utcnow()
        caixa.saldo_final = saldo_final_calculado
        caixa.status = 'fechado'

        db.session.commit()
        flash(f'Caixa fechado com sucesso!', 'success')
        return redirect(url_for('caixa_bp.relatorio_fechamento', caixa_id=id))
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao fechar o caixa: {e}', 'danger')
        return redirect(url_for('caixa_bp.list_caixas'))

@caixa_bp.route('/fechamento/<int:caixa_id>')
@login_required
def relatorio_fechamento(caixa_id):
    from sqlalchemy.orm import joinedload
    caixa = Caixa.query.options(joinedload(Caixa.operador)).get_or_404(caixa_id)
    
    vendas = Venda.query.filter_by(id_caixa=caixa_id).all()
    sangrias = Sangria.query.filter_by(id_caixa=caixa_id).all()
    
    total_vendas = sum(v.valor_total for v in vendas)
    total_sangrias = sum(s.valor for s in sangrias)

    # --- CONSULTA CORRIGIDA ---
    # Agora, a consulta junta Venda com Pagamento e agrupa pelo tipo de pagamento.
    vendas_por_pagamento = db.session.query(
        Pagamento.forma,
        func.sum(Pagamento.valor).label('total')
    ).join(Venda).filter(Venda.id_caixa == caixa_id).group_by(Pagamento.forma).all()

    resumo = {
        'total_vendas': total_vendas,
        'vendas_por_pagamento': vendas_por_pagamento,
        'total_sangrias': total_sangrias,
        'saldo_calculado': (caixa.saldo_inicial + total_vendas) - total_sangrias
    }

    if request.args.get('export') == 'pdf':
        pdf_content = gerar_pdf_fechamento(caixa, vendas, resumo)
        return Response(
            pdf_content,
            mimetype='application/pdf',
            headers={'Content-Disposition': f'attachment;filename=fechamento_caixa_{caixa_id}.pdf'}
        )

    # Precisamos renomear o campo para o template continuar funcionando
    resumo_para_template = resumo.copy()
    resumo_para_template['vendas_por_pagamento'] = [
        {'forma_pagamento': p.forma, 'total': p.total} for p in vendas_por_pagamento
    ]

    return render_template(
        'caixa/fechamento.html',
        caixa=caixa,
        vendas=vendas,
        sangrias=sangrias,
        resumo=resumo_para_template
    )