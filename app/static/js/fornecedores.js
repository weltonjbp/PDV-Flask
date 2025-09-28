// Adiciona uma confirmação antes de deletar um fornecedor
document.addEventListener('DOMContentLoaded', function() {
    const deleteForms = document.querySelectorAll('.form-delete');
    
    deleteForms.forEach(form => {
        form.addEventListener('submit', function(event) {
            const confirmed = confirm('Tem certeza que deseja deletar este fornecedor?');
            if (!confirmed) {
                event.preventDefault();
            }
        });
    });
});