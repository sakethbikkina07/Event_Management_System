// Navbar scroll
const navbar = document.getElementById('navbar');
if (navbar) {
  window.addEventListener('scroll', () => {
    navbar.classList.toggle('scrolled', window.scrollY > 20);
  });
}

// Mobile nav toggle
const navToggle = document.getElementById('navToggle');
const navLinks  = document.getElementById('navLinks');
if (navToggle && navLinks) {
  navToggle.addEventListener('click', () => navLinks.classList.toggle('open'));
  document.addEventListener('click', e => {
    if (!e.target.closest('.navbar')) navLinks.classList.remove('open');
  });
}

// Auto-dismiss flash after 5s
setTimeout(() => {
  document.querySelectorAll('.flash').forEach(el => {
    el.style.transition = 'all .4s ease';
    el.style.opacity = '0';
    el.style.transform = 'translateX(100px)';
    setTimeout(() => el.remove(), 400);
  });
}, 5000);

// Animate event cards on scroll
const cards = document.querySelectorAll('.event-card, .stat-card, .stat-item, .how-card, .cat-card');
cards.forEach(el => {
  el.style.opacity = '0';
  el.style.transform = 'translateY(24px)';
  el.style.transition = 'opacity .45s ease, transform .45s ease';
});

const revealObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry, i) => {
    if (entry.isIntersecting) {
      setTimeout(() => {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
      }, i * 60);
      revealObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.1 });
cards.forEach(el => revealObserver.observe(el));

// Toggle paid price field in forms
const isPaidCb  = document.getElementById('is_paid');
const priceGrp  = document.getElementById('price_group');
if (isPaidCb && priceGrp) {
  const toggle = () => { priceGrp.style.display = isPaidCb.checked ? 'block' : 'none'; };
  toggle();
  isPaidCb.addEventListener('change', toggle);
}
