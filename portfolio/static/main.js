// Efecto typing en el hero
(function () {
  var el = document.getElementById('typed-role');
  if (!el) return;

  var roles;
  try {
    roles = JSON.parse(el.getAttribute('data-roles'));
  } catch (e) {
    return;
  }
  if (!roles || !roles.length) return;

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    el.textContent = roles[0];
    return;
  }

  var roleIndex = 0;
  var charIndex = 0;
  var deleting = false;

  function tick() {
    var current = roles[roleIndex];

    if (!deleting) {
      charIndex++;
      el.textContent = current.slice(0, charIndex);
      if (charIndex === current.length) {
        deleting = true;
        setTimeout(tick, 2200);
        return;
      }
      setTimeout(tick, 70);
    } else {
      charIndex--;
      el.textContent = current.slice(0, charIndex);
      if (charIndex === 0) {
        deleting = false;
        roleIndex = (roleIndex + 1) % roles.length;
        setTimeout(tick, 400);
        return;
      }
      setTimeout(tick, 40);
    }
  }

  tick();
})();

// Scroll reveal con IntersectionObserver
(function () {
  var els = document.querySelectorAll('.reveal');
  if (!els.length) return;

  function showAll() {
    els.forEach(function (el) {
      el.classList.add('revealed');
    });
  }

  if (
    window.matchMedia('(prefers-reduced-motion: reduce)').matches ||
    !('IntersectionObserver' in window)
  ) {
    showAll();
    return;
  }

  var observer = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('revealed');
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
  );

  els.forEach(function (el) {
    observer.observe(el);
  });
})();

// Filtro de skills por categoría
(function () {
  var filters = document.querySelectorAll('.skill-filter');
  var items = document.querySelectorAll('.skill-item');
  if (!filters.length || !items.length) return;

  filters.forEach(function (btn) {
    btn.addEventListener('click', function () {
      filters.forEach(function (b) { b.classList.remove('active'); });
      btn.classList.add('active');

      var filter = btn.getAttribute('data-filter');
      items.forEach(function (item) {
        var match = filter === 'all' || item.getAttribute('data-category') === filter;
        item.classList.toggle('skill-dimmed', !match);
      });
    });
  });
})();

// Spotlight en las cards de skills: el glow sigue al cursor
(function () {
  if (window.matchMedia('(hover: none)').matches) return;

  document.querySelectorAll('.skill-box').forEach(function (box) {
    box.addEventListener('mousemove', function (e) {
      var rect = box.getBoundingClientRect();
      box.style.setProperty('--mx', (e.clientX - rect.left) + 'px');
      box.style.setProperty('--my', (e.clientY - rect.top) + 'px');
    });
  });
})();
