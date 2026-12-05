// CRM Application Main JavaScript
document.addEventListener('DOMContentLoaded', () => {
    console.log('Premium CRM Initialized');
    
    // Smooth transitions for nav links
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
        });
    });

    // Flash message auto-dismiss
    const flashes = document.querySelectorAll('.glass-card[style*="background: rgba"]');
    flashes.forEach(flash => {
        setTimeout(() => {
            flash.style.opacity = '0';
            flash.style.transition = 'opacity 0.5s ease';
            setTimeout(() => flash.remove(), 500);
        }, 5000);
    });
});
