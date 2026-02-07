document.addEventListener('DOMContentLoaded', function() {
  const helpLink = document.getElementById('help-link');
  const helpDropdown = document.getElementById('help-dropdown');

  helpLink.addEventListener('click', function(event) {
    event.preventDefault(); // Empêche la navigation
    helpDropdown.style.display = (helpDropdown.style.display === 'block') ? 'none' : 'block';
  });

  // Masque le menu déroulant si on clique en dehors
  document.addEventListener('click', function(event) {
    if (!helpLink.contains(event.target) && !helpDropdown.contains(event.target)) {
      helpDropdown.style.display = 'none';
    }
  });
});