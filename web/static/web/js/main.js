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

  // ── Navbar: sombra al hacer scroll ──
  const navbar = document.querySelector('.navbar-nanai');
  if (navbar) {
    const marcar = () => navbar.classList.toggle('scrolled', window.scrollY > 30);
    marcar();
    window.addEventListener('scroll', marcar, { passive: true });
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
