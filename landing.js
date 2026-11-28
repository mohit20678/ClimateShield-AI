/* ClimateShield AI - Landing page interactions */

document.addEventListener('DOMContentLoaded', () => {
  // Animated stat counters
  const stats = document.querySelectorAll('[data-count]');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  stats.forEach((el) => {
    const target = parseFloat(el.getAttribute('data-count'));
    const isDecimal = target % 1 !== 0;

    if (reduceMotion) {
      el.textContent = isDecimal ? target.toFixed(2) : target.toLocaleString();
      return;
    }

    let start = null;
    const duration = 1400;

    const step = (timestamp) => {
      if (!start) start = timestamp;
      const progress = Math.min((timestamp - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      const current = target * eased;
      el.textContent = isDecimal
        ? current.toFixed(2)
        : Math.round(current).toLocaleString();
      if (progress < 1) {
        requestAnimationFrame(step);
      } else {
        el.textContent = isDecimal ? target.toFixed(2) : target.toLocaleString();
      }
    };

    requestAnimationFrame(step);
  });

  // Smooth reveal of cards on scroll
  const cards = document.querySelectorAll('.card');
  if ('IntersectionObserver' in window && !reduceMotion) {
    cards.forEach((card) => {
      card.style.opacity = '0';
      card.style.transform = 'translateY(24px)';
      card.style.transition = 'opacity .6s ease, transform .6s ease';
    });

    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.style.opacity = '1';
          entry.target.style.transform = 'translateY(0)';
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.15 });

    cards.forEach((card) => observer.observe(card));
  }
});
