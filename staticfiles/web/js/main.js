// Espacio Nanai — main.js

document.addEventListener('DOMContentLoaded', () => {

  // ── Activar nav-link según URL actual ──
  const currentPath = window.location.pathname;
  document.querySelectorAll('.navbar-nanai .nav-link').forEach(link => {
    const href = link.getAttribute('href');
    if (href === currentPath || (href !== '/' && currentPath.startsWith(href))) {
      link.classList.add('active');
    }
  });

  // ── Scroll suave para anclas internas ──
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', e => {
      const target = document.querySelector(anchor.getAttribute('href'));
      if (target) {
        e.preventDefault();
        const offset = 80;
        const top = target.getBoundingClientRect().top + window.scrollY - offset;
        window.scrollTo({ top, behavior: 'smooth' });
        // Cerrar menú móvil si está abierto
        const navbar = document.getElementById('navbarMain');
        if (navbar && navbar.classList.contains('show')) {
          const toggler = document.querySelector('.navbar-toggler');
          if (toggler) toggler.click();
        }
      }
    });
  });

  // ── Animación de entrada en scroll (IntersectionObserver) ──
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });

  document.querySelectorAll('.service-card, .team-card, .video-card, .recurso-card, .team-detail-card, .service-detail-card').forEach(el => {
    el.classList.add('fade-in-card');
    observer.observe(el);
  });

  // ── Navbar sombra al hacer scroll ──
  const navbar = document.querySelector('.navbar-nanai');
  if (navbar) {
    window.addEventListener('scroll', () => {
      if (window.scrollY > 30) {
        navbar.style.boxShadow = '0 4px 20px rgba(166,30,77,.18)';
      } else {
        navbar.style.boxShadow = '0 2px 12px rgba(166,30,77,.08)';
      }
    }, { passive: true });
  }

  // ── Botón "volver arriba" dinámico ──
  const backTop = document.createElement('button');
  backTop.innerHTML = '<i class="bi bi-arrow-up"></i>';
  backTop.className = 'back-to-top';
  backTop.setAttribute('aria-label', 'Volver arriba');
  document.body.appendChild(backTop);

  window.addEventListener('scroll', () => {
    backTop.classList.toggle('visible', window.scrollY > 400);
  }, { passive: true });

  backTop.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });

});
