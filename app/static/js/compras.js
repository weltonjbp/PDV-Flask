document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('search-produto');
    const productDataList = document.getElementById('lista-produtos');
    const itemsTableBody = document.getElementById('itens-body');
    const totalSpan = document.getElementById('total-compra');
    
    let selectedProducts = {}; // Armazena os produtos selecionados para o autocompletar

    // 1. BUSCA DE PRODUTOS (AUTOCOMPLETAR)
    searchInput.addEventListener('input', async function() {
        const query = searchInput.value;
        if (query.length < 2) {
            productDataList.innerHTML = '';
            return;
        }

        try {
            const response = await fetch(`/compras/api/search-produtos?q=${query}`);
            const products = await response.json();
            
            productDataList.innerHTML = ''; // Limpa sugestões antigas
            selectedProducts = {}; // Limpa o mapa de produtos

            products.forEach(product => {
                const option = document.createElement('option');
                option.value = product.text;
                option.dataset.id = product.id;
                productDataList.appendChild(option);
                selectedProducts[product.text] = product; // Mapeia nome para objeto produto
            });
        } catch (error) {
            console.error('Erro ao buscar produtos:', error);
        }
    });

    // 2. ADICIONAR ITEM À TABELA
    searchInput.addEventListener('change', function() {
        const productName = searchInput.value;
        const product = selectedProducts[productName];

        if (product && !document.querySelector(`tr[data-id-produto="${product.id}"]`)) {
            const row = document.createElement('tr');
            row.dataset.idProduto = product.id;
            
            row.innerHTML = `
                <td>
                    ${product.text}
                    <input type="hidden" name="produto_id[]" value="${product.id}">
                </td>
                <td><input type="number" name="quantidade[]" class="form-control quantidade" value="1" min="0.01" step="0.01"></td>
                <td><input type="number" name="preco_custo[]" class="form-control preco-custo" value="${product.custo.toFixed(2)}" min="0.01" step="0.01"></td>
                <td class="subtotal">R$ ${product.custo.toFixed(2)}</td>
                <td><button type="button" class="btn btn-danger btn-sm remover-item">X</button></td>
            `;
            
            itemsTableBody.appendChild(row);
            searchInput.value = ''; // Limpa o campo de busca
            productDataList.innerHTML = '';
            
            updateTotals();
        }
    });

    // 3. ATUALIZAR TOTAIS E REMOVER ITEM
    itemsTableBody.addEventListener('input', function(event) {
        if (event.target.classList.contains('quantidade') || event.target.classList.contains('preco-custo')) {
            updateTotals();
        }
    });
    
    itemsTableBody.addEventListener('click', function(event) {
        if (event.target.classList.contains('remover-item')) {
            event.target.closest('tr').remove();
            updateTotals();
        }
    });
    
    // 4. FUNÇÃO PARA CALCULAR TOTAIS
    function updateTotals() {
        let total = 0;
        const rows = itemsTableBody.querySelectorAll('tr');
        
        rows.forEach(row => {
            const quantidade = parseFloat(row.querySelector('.quantidade').value) || 0;
            const precoCusto = parseFloat(row.querySelector('.preco-custo').value) || 0;
            const subtotal = quantidade * precoCusto;
            
            row.querySelector('.subtotal').textContent = `R$ ${subtotal.toFixed(2)}`;
            total += subtotal;
        });
        
        totalSpan.textContent = total.toFixed(2);
    }
});