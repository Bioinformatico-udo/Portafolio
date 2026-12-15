// ===== Mobile nav toggle =====
const navToggle = document.getElementById('navToggle');
const navMenu = document.getElementById('navMenu');

function closeMenu() {
  if (!navMenu || !navToggle) return;
  navMenu.classList.remove('open');
  navToggle.setAttribute('aria-expanded', 'false');
  navToggle.innerHTML = '<i class="fa-solid fa-bars"></i>';
}

if (navToggle && navMenu) {
  navToggle.addEventListener('click', (e) => {
    e.stopPropagation();
    const isOpen = navMenu.classList.toggle('open');
    navToggle.setAttribute('aria-expanded', String(isOpen));
    navToggle.innerHTML = isOpen
      ? '<i class="fa-solid fa-xmark"></i>'
      : '<i class="fa-solid fa-bars"></i>';
  });

  navMenu.querySelectorAll('a').forEach(link => {
    link.addEventListener('click', closeMenu);
  });
}

// ===== Cerrar menú móvil al hacer clic fuera =====
document.addEventListener('click', (e) => {
  if (!navMenu || !navToggle) return;
  const isOpen = navMenu.classList.contains('open');
  const clickedInside = navMenu.contains(e.target) || navToggle.contains(e.target);
  if (isOpen && !clickedInside) closeMenu();
});

// ===== Cerrar menú al redimensionar a desktop =====
window.addEventListener('resize', () => {
  if (window.innerWidth > 860 && navMenu?.classList.contains('open')) closeMenu();
});

// ===== Navbar shadow on scroll =====
const navbar = document.getElementById('navbar');
if (navbar) {
  window.addEventListener('scroll', () => {
    navbar.style.boxShadow = window.scrollY > 10
      ? '0 6px 20px rgba(0,0,0,.08)'
      : 'none';
  }, { passive: true });
}

// ===== Dynamic year =====
const yearEl = document.getElementById('year');
if (yearEl) yearEl.textContent = new Date().getFullYear();

// ===== Active nav link highlighting (scrollspy) =====
const sections = document.querySelectorAll('section[id]');
const navLinks = document.querySelectorAll('.nav-menu a[href^="#"]');

if (sections.length && navLinks.length) {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const id = entry.target.id;
        navLinks.forEach(link => {
          link.classList.toggle('active', link.getAttribute('href') === `#${id}`);
        });
      }
    });
  }, { rootMargin: '-40% 0px -55% 0px' });

  sections.forEach(sec => observer.observe(sec));
}

// ===== Escape key closes mobile menu =====
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeMenu();
});