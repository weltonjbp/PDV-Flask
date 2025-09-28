# app/utils/pdf_utils.py
from fpdf import FPDF
from datetime import datetime

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'Relatorio do Sistema', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        data_geracao = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        self.cell(0, 10, f'Gerado em: {data_geracao}', 0, 0, 'L')
        self.cell(0, 10, f'Pagina {self.page_no()}', 0, 0, 'R')

def gerar_pdf_estoque(produtos):
    pdf = PDF()
    pdf.add_page()
    
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'Relatorio de Posicao de Estoque', 0, 1, 'C')
    pdf.ln(10)

    pdf.set_font('Arial', 'B', 10)
    pdf.cell(15, 10, 'ID', 1)
    pdf.cell(100, 10, 'Descricao', 1)
    pdf.cell(30, 10, 'Estoque Min.', 1)
    pdf.cell(30, 10, 'Estoque Atual', 1)
    pdf.ln()

    pdf.set_font('Arial', '', 10)
    for produto in produtos:
        fill = produto.estoque_atual <= produto.estoque_minimo
        if fill:
            pdf.set_fill_color(255, 221, 221)

        pdf.cell(15, 10, str(produto.id_produto), 1, 0, 'L', fill)
        pdf.cell(100, 10, produto.descricao, 1, 0, 'L', fill)
        pdf.cell(30, 10, str(produto.estoque_minimo), 1, 0, 'C', fill)
        pdf.cell(30, 10, str(produto.estoque_atual), 1, 1, 'C', fill)

    return bytes(pdf.output(dest='S'))


def gerar_pdf_fechamento(caixa, vendas, resumo):
    pdf = PDF(orientation='P', unit='mm', format='A4')
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, f'Relatorio de Fechamento do Caixa #{caixa.id_caixa}', 0, 1, 'C')
    pdf.ln(10)

    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Resumo do Caixa', 0, 1, 'L')
    pdf.set_font('Arial', '', 10)
    pdf.cell(40, 7, 'Data Abertura:', 0, 0)
    pdf.cell(0, 7, caixa.data_abertura.strftime('%d/%m/%Y %H:%M'), 0, 1)
    pdf.cell(40, 7, 'Data Fechamento:', 0, 0)
    pdf.cell(0, 7, caixa.data_fechamento.strftime('%d/%m/%Y %H:%M') if caixa.data_fechamento else 'CAIXA ABERTO', 0, 1)
    pdf.cell(40, 7, 'Operador:', 0, 0)
    pdf.cell(0, 7, caixa.operador.username if caixa.operador else 'N/A', 0, 1)
    pdf.ln(5)

    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Resumo Financeiro', 0, 1, 'L')
    pdf.set_font('Arial', '', 10)
    pdf.cell(45, 7, 'Saldo Inicial (Suprimento):', 0, 0)
    pdf.cell(0, 7, f'R$ {caixa.saldo_inicial:.2f}', 0, 1)
    pdf.cell(45, 7, 'Total de Vendas:', 0, 0)
    pdf.cell(0, 7, f'R$ {resumo["total_vendas"]:.2f}', 0, 1)
    pdf.cell(45, 7, 'Total de Sangrias:', 0, 0)
    pdf.cell(0, 7, f'- R$ {resumo["total_sangrias"]:.2f}', 0, 1)
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(45, 7, 'Saldo Final (Calculado):', 0, 0)
    saldo_final = caixa.saldo_final if caixa.saldo_final is not None else resumo['saldo_calculado']
    pdf.cell(0, 7, f'R$ {saldo_final:.2f}', 0, 1)
    pdf.ln(10)

    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Entradas por Forma de Pagamento', 0, 1, 'L')
    pdf.set_font('Arial', '', 10)
    
    # --- AQUI ESTÁ A CORREÇÃO ---
    # Acessa 'pagamento.forma' em vez de 'pagamento.forma_pagamento'
    for pagamento in resumo['vendas_por_pagamento']:
        pdf.cell(40, 7, f'{pagamento.forma}:', 0, 0)
        pdf.cell(0, 7, f'R$ {pagamento.total:.2f}', 0, 1)
    pdf.ln(10)

    if vendas:
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'Detalhes das Vendas', 0, 1, 'L')
        pdf.set_font('Arial', 'B', 9)
        pdf.cell(20, 7, 'ID Venda', 1, 0, 'C')
        pdf.cell(30, 7, 'Hora', 1, 0, 'C')
        pdf.cell(110, 7, 'Cliente', 1, 0, 'L')
        pdf.cell(30, 7, 'Valor Total', 1, 1, 'R')
        pdf.set_font('Arial', '', 9)
        for venda in vendas:
            cliente_nome = venda.cliente.nome_razao if venda.cliente else 'Consumidor Final'
            pdf.cell(20, 7, str(venda.id_venda), 1, 0, 'C')
            pdf.cell(30, 7, venda.data_venda.strftime('%H:%M:%S'), 1, 0, 'C')
            pdf.cell(110, 7, cliente_nome, 1, 0, 'L')
            pdf.cell(30, 7, f'R$ {venda.valor_total:.2f}', 1, 1, 'R')

    return bytes(pdf.output(dest='S'))