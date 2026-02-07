// JavaScript pour afficher/masquer le formulaire
document.addEventListener('DOMContentLoaded', function() {
  const contactLink = document.getElementById('contact-link');
  const formOverlay = document.getElementById('form-overlay');
  const closeFormButton = document.getElementById('close-form');

  contactLink.addEventListener('click', function(event) {
    event.preventDefault(); // Empêche le lien de naviguer
    formOverlay.style.display = 'flex'; // Affiche le formulaire
  });

  closeFormButton.addEventListener('click', function() {
    formOverlay.style.display = 'none'; // Masque le formulaire
  });




  
});



