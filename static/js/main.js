/* GameCode Main JS */
document.addEventListener('DOMContentLoaded', function() {
  // Auto-dismiss alerts after 4 seconds
  document.querySelectorAll('.alert.alert-dismissible').forEach(function(alert) {
    setTimeout(function() {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 4000);
  });

  // Animate XP bar on load
  document.querySelectorAll('.progress-bar').forEach(function(bar) {
    const target = bar.style.width;
    bar.style.width = '0%';
    requestAnimationFrame(function() {
      setTimeout(function() {
        bar.style.transition = 'width 1s ease';
        bar.style.width = target;
      }, 100);
    });
  });

  // Tooltip initialization
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(function(el) {
    new bootstrap.Tooltip(el);
  });
});

// CSRF helper
function getCsrfToken() {
  const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
  return cookie ? cookie.split('=')[1] : '';
}

// XP notification popup
function showXPGain(amount, message) {
  const el = document.createElement('div');
  el.className = 'position-fixed top-0 end-0 m-3 p-3 rounded-3 text-dark fw-bold';
  el.style.cssText = 'background:#ffc107;z-index:9999;animation:slideIn 0.3s ease';
  el.innerHTML = `<i class="bi bi-lightning-fill me-1"></i>+${amount} XP! ${message || ''}`;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 3000);
}

// Level up animation
function showLevelUp(newLevel) {
  const el = document.createElement('div');
  el.className = 'position-fixed top-50 start-50 translate-middle text-center p-5 rounded-4';
  el.style.cssText = 'background:rgba(0,0,0,0.9);z-index:9999;border:2px solid #ffc107;min-width:300px';
  el.innerHTML = `
    <div class="display-1 mb-2">🎉</div>
    <h2 class="text-warning">Level Up!</h2>
    <p class="text-light">You reached <strong class="text-warning">${newLevel}</strong>!</p>
    <button class="btn btn-warning" onclick="this.closest('div').remove()">Awesome!</button>
  `;
  document.body.appendChild(el);
}
