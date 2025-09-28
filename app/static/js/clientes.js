// Adiciona uma confirmação antes de deletar um cliente
document.addEventListener('DOMContentLoaded', function() {
    const deleteForms = document.querySelectorAll('.form-delete');
    
    deleteForms.forEach(form => {
        form.addEventListener('submit', function(event) {
            const confirmed = confirm('Tem certeza que deseja deletar este cliente? Esta ação não pode ser desfeita.');
            if (!confirmed) {
                event.preventDefault(); // Cancela o envio do formulário
            }
        });
    });
});