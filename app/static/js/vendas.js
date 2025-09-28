// Usamos uma função auto-executável (IIFE) para encapsular o código,
// evitando conflitos e expondo apenas o necessário para o escopo global.
(function() {
    let addItemToSale, addNewPaymentLine, updateTotals;

    document.addEventListener('DOMContentLoaded', function () {
        const formVenda = document.getElementById('form-venda');
        if (!formVenda) return;

        const ui = {
            searchInput: document.getElementById('search-produto-venda'),
            searchResultsContainer: document.getElementById('search-results-container'),
            itemsTableBody: document.getElementById('itens-venda-body'),
            formVenda,
            acrescimoInput: document.getElementById('acrescimo'),
            descontoInput: document.getElementById('desconto'),
            subtotalSpan: document.getElementById('subtotal-venda'),
            totalVendaSpan: document.getElementById('total-venda'),
            totalPagoSpan: document.getElementById('total-pago'),
            trocoVendaSpan: document.getElementById('troco-venda'),
            finalizarVendaBtn: document.getElementById('finalizar-venda-btn'),
            pagamentosContainer: document.getElementById('pagamentos-container'),
            addPagamentoBtn: document.getElementById('add-pagamento-btn'),
            modal: document.getElementById('parcelamento-modal'),
        };

        let productCache = {};
        let selectedResultIndex = -1;
        let isSubmittingAfterParcelas = false; 

        function updateItemIdentifiers() {
            const allRows = ui.itemsTableBody.querySelectorAll('tr');
            allRows.forEach((row, index) => {
                const identifierCell = row.querySelector('.item-identifier');
                if (identifierCell) {
                    identifierCell.textContent = index + 1;
                }
            });
        }

        function checkStockLevels() {
            let isStockOk = true;
            ui.itemsTableBody.querySelectorAll('tr').forEach(row => {
                const quantidadeInput = row.querySelector('.quantidade-venda');
                const estoqueDisponivel = parseFloat(row.dataset.estoque);
                const quantidadeDesejada = parseFloat(quantidadeInput.value) || 0;
                
                const hasError = quantidadeDesejada > estoqueDisponivel;
                row.classList.toggle('estoque-insuficiente', hasError);
                if (hasError) isStockOk = false;
            });

            ui.finalizarVendaBtn.disabled = !isStockOk;
            ui.finalizarVendaBtn.classList.toggle('opacity-50', !isStockOk);
            ui.finalizarVendaBtn.classList.toggle('cursor-not-allowed', !isStockOk);
            ui.finalizarVendaBtn.title = isStockOk ? '' : 'Ajuste os itens com estoque insuficiente para continuar.';
        }

        addNewPaymentLine = function() {
            const totalVenda = parseFloat(ui.totalVendaSpan.textContent) || 0;
            const totalPago = parseFloat(ui.totalPagoSpan.textContent) || 0;
            const valorRestante = totalVenda - totalPago;

            const paymentDiv = document.createElement('div');
            paymentDiv.className = 'grid grid-cols-3 gap-2 items-center payment-line';
            paymentDiv.innerHTML = `
                <div class="col-span-1">
                    <select name="forma_pagamento[]" class="w-full px-2 py-1.5 border border-gray-300 rounded-md text-sm forma-pagamento-select">
                        <option value="Dinheiro">Dinheiro</option>
                        <option value="Cartão de Débito">Cartão de Débito</option>
                        <option value="Cartão de Crédito">Cartão de Crédito</option>
                        <option value="PIX">PIX</option>
                        <option value="A Prazo">A Prazo</option>
                    </select>
                </div>
                <div class="col-span-1">
                    <input type="number" name="valor_pago[]" value="${valorRestante > 0 ? valorRestante.toFixed(2) : '0.00'}" step="0.01" class="w-full px-2 py-1 border border-gray-300 rounded-md text-sm valor-pago-input">
                </div>
                <div class="col-span-1 text-right">
                    <button type="button" class="bg-red-500 hover:bg-red-600 text-white font-bold py-1 px-2 rounded text-xs remove-payment-btn">X</button>
                </div>
            `;
            ui.pagamentosContainer.appendChild(paymentDiv);
            updateTotals();
        };
        
        updateTotals = function() {
            let subtotal = 0;
            ui.itemsTableBody.querySelectorAll('tr').forEach(row => {
                const quantidade = parseFloat(row.querySelector('.quantidade-venda').value) || 0;
                const precoUnitario = parseFloat(row.querySelector('.preco-unitario').textContent.replace('R$ ', '')) || 0;
                const subtotalLinha = quantidade * precoUnitario;
                row.querySelector('.subtotal').textContent = `R$ ${subtotalLinha.toFixed(2)}`;
                subtotal += subtotalLinha;
            });

            const acrescimo = parseFloat(ui.acrescimoInput.value) || 0;
            const desconto = parseFloat(ui.descontoInput.value) || 0;
            const totalVenda = subtotal + acrescimo - desconto;

            let totalPago = 0;
            ui.pagamentosContainer.querySelectorAll('.payment-line').forEach(line => {
                totalPago += parseFloat(line.querySelector('.valor-pago-input').value) || 0;
            });

            const troco = totalPago > totalVenda ? totalPago - totalVenda : 0;

            ui.subtotalSpan.textContent = subtotal.toFixed(2);
            ui.totalVendaSpan.textContent = totalVenda.toFixed(2);
            ui.totalPagoSpan.textContent = totalPago.toFixed(2);
            ui.trocoVendaSpan.textContent = troco.toFixed(2);
            
            updateItemIdentifiers();
            checkStockLevels();
        };

        addItemToSale = function(product) {
            if (!product) return;
            const existingRow = ui.itemsTableBody.querySelector(`tr[data-id-produto="${product.id}"]`);

            if (existingRow) {
                const quantidadeInput = existingRow.querySelector('.quantidade-venda');
                quantidadeInput.value = parseFloat(quantidadeInput.value) + 1;
            } else {
                const row = document.createElement('tr');
                row.dataset.idProduto = product.id;
                row.dataset.estoque = product.estoque; 
                row.innerHTML = `
                    <td class="px-2 py-2 text-2xl font-bold text-gray-500 text-center align-middle item-identifier"></td>
                    <td class="px-4 py-2 text-sm text-gray-700 align-middle">
                        ${product.text}
                        <input type="hidden" name="produto_id[]" value="${product.id}">
                        <input type="hidden" name="preco_unitario[]" value="${product.preco.toFixed(2)}">
                    </td>
                    <td class="px-4 py-2 align-middle">
                        <input type="number" name="quantidade[]" class="w-20 px-2 py-1 border border-gray-300 rounded-md quantidade-venda" value="${product.quantidade || 1}" min="1" step="1">
                    </td>
                    <td class="px-4 py-2 text-sm text-gray-700 align-middle preco-unitario">R$ ${product.preco.toFixed(2)}</td>
                    <td class="px-4 py-2 text-sm font-semibold text-gray-800 align-middle subtotal">R$ ${product.preco.toFixed(2)}</td>
                    <td class="px-4 py-2 text-right align-middle">
                        <button type="button" class="bg-red-500 hover:bg-red-600 text-white font-bold py-1 px-2 rounded text-xs remover-item-venda">X</button>
                    </td>
                `;
                ui.itemsTableBody.appendChild(row);
            }
            updateTotals();
        };

        if (ui.modal) {
            const modalUI = {
                qtdParcelasInput: document.getElementById('qtd_parcelas'),
                primeiroVencimentoInput: document.getElementById('primeiro_vencimento'),
                intervaloDiasInput: document.getElementById('intervalo_dias'),
                gerarParcelasBtn: document.getElementById('gerar-parcelas-btn'),
                parcelasTableBody: document.getElementById('parcelas-table-body'),
                confirmarParcelamentoBtn: document.getElementById('confirmar-parcelamento-btn'),
                cancelarParcelamentoBtn: document.getElementById('cancelar-parcelamento-btn')
            };
            
            const hoje = new Date();
            const defaultDate = new Date();
            defaultDate.setDate(hoje.getDate() + 30);
            modalUI.primeiroVencimentoInput.value = defaultDate.toISOString().split('T')[0];

            ui.formVenda.addEventListener('submit', function (event) {
                if (isSubmittingAfterParcelas) { return; }
                if (ui.finalizarVendaBtn.disabled) { event.preventDefault(); alert('Venda bloqueada. Verifique o estoque.'); return; }
                
                let isAPrazo = Array.from(ui.pagamentosContainer.querySelectorAll('.forma-pagamento-select')).some(select => select.value === 'A Prazo');
                
                if (isAPrazo) {
                    event.preventDefault();
                    if (ui.itemsTableBody.querySelectorAll('tr').length === 0) { alert('Adicione pelo menos um item.'); return; }
                    if (!document.getElementById('id_cliente').value) { alert('Selecione um cliente para venda a prazo.'); return; }
                    ui.modal.classList.remove('hidden');
                    modalUI.gerarParcelasBtn.click();
                }
            });

            modalUI.cancelarParcelamentoBtn.addEventListener('click', () => {
                isSubmittingAfterParcelas = false; // Reseta a flag
                ui.modal.classList.add('hidden');
            });

            modalUI.confirmarParcelamentoBtn.addEventListener('click', () => {
                if (modalUI.parcelasTableBody.querySelectorAll('tr').length === 0) {
                    alert('Gere as parcelas antes de confirmar.'); return;
                }
                isSubmittingAfterParcelas = true;
                ui.modal.classList.add('hidden');
                ui.formVenda.submit();
            });

            modalUI.gerarParcelasBtn.addEventListener('click', () => {
                ui.formVenda.querySelectorAll('input[name^="parcela_"]').forEach(el => el.remove());
                let valorAPrazo = 0;
                ui.pagamentosContainer.querySelectorAll('.payment-line').forEach(line => {
                    if (line.querySelector('.forma-pagamento-select').value === 'A Prazo') {
                        valorAPrazo += parseFloat(line.querySelector('.valor-pago-input').value) || 0;
                    }
                });

                const qtd = parseInt(modalUI.qtdParcelasInput.value) || 1;
                const primeiro = new Date(modalUI.primeiroVencimentoInput.value + 'T00:00:00');
                const intervalo = parseInt(modalUI.intervaloDiasInput.value) || 30;
                modalUI.parcelasTableBody.innerHTML = '';
                const totalCentavos = Math.round(valorAPrazo * 100);
                const baseParcela = Math.floor(totalCentavos / qtd);
                let resto = totalCentavos - (baseParcela * qtd);

                for (let i = 1; i <= qtd; i++) {
                    let valorCentavos = baseParcela;
                    if (resto > 0) { valorCentavos++; resto--; }
                    const venc = new Date(primeiro);
                    venc.setDate(venc.getDate() + (intervalo * (i - 1)));
                    const vencISO = venc.toISOString().split('T')[0];
                    const valorFinal = (valorCentavos / 100).toFixed(2);

                    modalUI.parcelasTableBody.innerHTML += `<tr><td class="px-4 py-2 text-sm">${i}</td><td class="px-4 py-2 text-sm">${venc.toLocaleDateString('pt-BR', { timeZone: 'UTC' })}</td><td class="px-4 py-2 text-sm text-right">R$ ${valorFinal}</td></tr>`;
                    
                    const inputValor = document.createElement('input');
                    inputValor.type = 'hidden'; inputValor.name = 'parcela_valor[]'; inputValor.value = valorFinal;
                    ui.formVenda.appendChild(inputValor);
                    
                    const inputVenc = document.createElement('input');
                    inputVenc.type = 'hidden'; inputVenc.name = 'parcela_vencimento[]'; inputVenc.value = vencISO;
                    ui.formVenda.appendChild(inputVenc);
                }
            });
        }

        function highlightSelectedItem() {
            const results = ui.searchResultsContainer.querySelectorAll('a');
            results.forEach((item, index) => item.classList.toggle('bg-gray-200', index === selectedResultIndex));
        }
        
        if (ui.searchInput) {
            ui.searchInput.addEventListener('input', async () => {
                const query = ui.searchInput.value;
                selectedResultIndex = -1;
                if (query.length < 2) { ui.searchResultsContainer.innerHTML = ''; ui.searchResultsContainer.classList.add('hidden'); return; }
                try {
                    const response = await fetch(`/vendas/api/search-produtos-venda?q=${query}`);
                    const products = await response.json();
                    ui.searchResultsContainer.innerHTML = '';
                    productCache = {};
                    if (products.length > 0) {
                        products.forEach(p => {
                            productCache[p.id] = p;
                            const resultItem = document.createElement('a');
                            resultItem.href = '#';
                            resultItem.className = 'block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100';
                            resultItem.textContent = `${p.text} - Estoque: ${p.estoque}`;
                            resultItem.dataset.productId = p.id;
                            ui.searchResultsContainer.appendChild(resultItem);
                        });
                        ui.searchResultsContainer.classList.remove('hidden');
                    } else { ui.searchResultsContainer.classList.add('hidden'); }
                } catch (error) { console.error('Erro ao buscar produtos:', error); }
            });

            ui.searchInput.addEventListener('keydown', async (e) => {
                const results = ui.searchResultsContainer.querySelectorAll('a');
                if (e.key === 'ArrowDown') { e.preventDefault(); if (results.length > 0) { selectedResultIndex = (selectedResultIndex + 1) % results.length; highlightSelectedItem(); } }
                else if (e.key === 'ArrowUp') { e.preventDefault(); if (results.length > 0) { selectedResultIndex = (selectedResultIndex - 1 + results.length) % results.length; highlightSelectedItem(); } }
                else if (e.key === 'Enter') {
                    e.preventDefault();
                    if (selectedResultIndex > -1 && results[selectedResultIndex]) { results[selectedResultIndex].click(); }
                    else {
                        const codigo = ui.searchInput.value.trim();
                        if (!codigo) return;
                        try {
                            const resp = await fetch(`/vendas/api/produto-por-codigo/${codigo}`);
                            if (resp.ok) { const product = await resp.json(); addItemToSale(product); ui.searchInput.value = ''; ui.searchResultsContainer.classList.add('hidden'); }
                            else { alert('Produto não encontrado.'); }
                        } catch (err) { console.error('Erro ao buscar por código de barras:', err); }
                    }
                }
            });
        }
        
        if (ui.searchResultsContainer) {
            ui.searchResultsContainer.addEventListener('click', (e) => {
                e.preventDefault();
                if (e.target.tagName === 'A') {
                    const product = productCache[e.target.dataset.productId];
                    if (product) { addItemToSale(product); ui.searchInput.value = ''; ui.searchResultsContainer.classList.add('hidden'); ui.searchInput.focus(); }
                }
            });
        }

        document.addEventListener('click', (e) => {
            if (ui.searchResultsContainer && !ui.searchResultsContainer.contains(e.target) && e.target !== ui.searchInput) {
                ui.searchResultsContainer.classList.add('hidden');
            }
        });

        if (ui.itemsTableBody) {
            ui.itemsTableBody.addEventListener('input', updateTotals);
            ui.itemsTableBody.addEventListener('click', e => {
                if (e.target.classList.contains('remover-item-venda')) { e.target.closest('tr').remove(); updateTotals(); }
            });
        }

        [ui.acrescimoInput, ui.descontoInput].forEach(el => el?.addEventListener('input', updateTotals));
        
        ui.addPagamentoBtn.addEventListener('click', addNewPaymentLine);
        
        ui.pagamentosContainer.addEventListener('input', e => {
            if (e.target.classList.contains('valor-pago-input') || e.target.classList.contains('forma-pagamento-select')) {
                updateTotals();
            }
        });

        ui.pagamentosContainer.addEventListener('click', function(e) {
            if (e.target.classList.contains('remove-payment-btn')) {
                e.target.closest('.payment-line').remove();
                updateTotals();
            }
        });

        // --- INICIALIZAÇÃO ---
        if (document.querySelectorAll('.payment-line').length === 0) {
            addNewPaymentLine();
        } else {
            updateTotals();
        }

        window.pdvFunctions = {
            addItemToSale,
            addNewPaymentLine,
            updateTotals
        };
    });
})();