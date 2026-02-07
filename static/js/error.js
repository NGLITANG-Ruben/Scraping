 
function continueScraping() {
    {% if task_id %}
      window.location.href = "{{ url_for('continue_scraping', task_id=task_id) }}";
    {% endif %}
}

// Empêcher le clic en dehors de la modal de la fermer
document.querySelector('.error-overlay').addEventListener('click', function(e) {
    e.stopPropagation();
});

// Fermer la modal en cliquant sur le fond
document.body.addEventListener('click', function() {
    window.history.back();
});
    