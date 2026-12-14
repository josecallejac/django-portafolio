// Efecto typing sutil en el rol técnico del hero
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
  var charIndex = roles[0].length;
  var deleting = true;

  function tick() {
    var current = roles[roleIndex];

    if (!deleting) {
      charIndex++;
      el.textContent = current.slice(0, charIndex);
      if (charIndex === current.length) {
        deleting = true;
        setTimeout(tick, 2600);
        return;
      }
      setTimeout(tick, 58 + Math.random() * 40);
    } else {
      charIndex--;
      el.textContent = current.slice(0, charIndex);
      if (charIndex === 0) {
        deleting = false;
        roleIndex = (roleIndex + 1) % roles.length;
        setTimeout(tick, 380);
        return;
      }
      setTimeout(tick, 32);
    }
  }

  setTimeout(tick, 2600);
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
    { threshold: 0.1, rootMargin: '0px 0px -30px 0px' }
  );

  els.forEach(function (el) {
    observer.observe(el);
  });
})();

// Filtro de skills, pilares y ribbon por categoría
(function () {
  var filters = document.querySelectorAll('.skill-filter');
  var items = document.querySelectorAll('.skill-item, .pillar-item, .marquee-item');
  if (!filters.length || !items.length) return;

  filters.forEach(function (btn) {
    btn.addEventListener('click', function () {
      filters.forEach(function (b) {
        b.classList.remove('active');
        b.setAttribute('aria-pressed', 'false');
      });
      btn.classList.add('active');
      btn.setAttribute('aria-pressed', 'true');

      var filter = btn.getAttribute('data-filter');
      items.forEach(function (item) {
        var match = filter === 'all' || item.getAttribute('data-category') === filter;
        item.classList.toggle('skill-dimmed', !match);
      });
    });
  });
})();

// Spotlight sutil en las tarjetas del ledger de skills
(function () {
  if (window.matchMedia('(hover: none)').matches) return;

  var boxes = document.querySelectorAll('.skill-box');
  boxes.forEach(function (box) {
    var ticking = false;

    box.addEventListener('mousemove', function (e) {
      if (!ticking) {
        window.requestAnimationFrame(function () {
          var rect = box.getBoundingClientRect();
          box.style.setProperty('--mx', (e.clientX - rect.left) + 'px');
          box.style.setProperty('--my', (e.clientY - rect.top) + 'px');
          ticking = false;
        });
        ticking = true;
      }
    });
  });
})();

// Scroll-spy discreto en el navbar
(function () {
  var sections = document.querySelectorAll('section[id]');
  var navLinks = document.querySelectorAll('.app-navbar .nav-link[href*="#"]');
  if (!sections.length || !navLinks.length || !('IntersectionObserver' in window)) return;

  var linkByHash = {};
  navLinks.forEach(function (link) {
    var href = link.getAttribute('href') || '';
    var idx = href.indexOf('#');
    if (idx !== -1) {
      linkByHash[href.slice(idx + 1)] = link;
    }
  });

  var spy = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var id = entry.target.id;
        Object.keys(linkByHash).forEach(function (key) {
          linkByHash[key].classList.toggle('is-active', key === id);
        });
      });
    },
    { rootMargin: '-35% 0px -55% 0px', threshold: 0 }
  );

  sections.forEach(function (sec) {
    if (linkByHash[sec.id]) spy.observe(sec);
  });
})();

// Envío asíncrono del formulario de contacto con Fetch API y Toast
(function () {
  var form = document.querySelector('.form-modern');
  if (!form) return;

  var submitBtn = form.querySelector('button[type="submit"]');
  var originalBtnText = submitBtn ? submitBtn.innerHTML : '';
  var toastEl = document.getElementById('app-toast');
  var toastText = document.getElementById('toast-body-text');
  var toast;

  if (toastEl && typeof bootstrap !== 'undefined') {
    toast = new bootstrap.Toast(toastEl, { delay: 4000 });
  }

  function showToast(message, type) {
    if (!toast) return;
    toastEl.className = 'toast align-items-center border-0 text-white bg-' + (type === 'success' ? 'success' : 'danger');
    toastText.textContent = message;
    toast.show();
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();

    form.querySelectorAll('.is-invalid').forEach(function (el) {
      el.classList.remove('is-invalid');
    });
    form.querySelectorAll('.invalid-feedback').forEach(function (el) {
      el.textContent = '';
    });

    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-2"></i> Enviando...';
    }

    var formData = new FormData(form);

    fetch(form.getAttribute('action') || window.location.href, {
      method: 'POST',
      body: formData,
      headers: {
        'X-Requested-With': 'XMLHttpRequest',
        'Accept': 'application/json'
      }
    })
      .then(function (response) {
        if (!response.ok) {
          throw new Error('Network response was not ok');
        }
        return response.json();
      })
      .then(function (data) {
        if (data.success) {
          showToast(data.message || '¡Gracias por tu mensaje! Te responderé pronto.', 'success');
          form.reset();
        } else {
          showToast('Revisa los campos del formulario.', 'danger');
          if (data.errors) {
            Object.keys(data.errors).forEach(function (fieldName) {
              var input = form.querySelector('[name="' + fieldName + '"]');
              if (input) {
                input.classList.add('is-invalid');
                var errorDiv = form.querySelector('#error-id_' + fieldName) || form.querySelector('#error-' + input.id);
                if (errorDiv && data.errors[fieldName].length) {
                  errorDiv.textContent = data.errors[fieldName][0].message;
                }
              }
            });
          }
        }
      })
      .catch(function (err) {
        showToast('Ocurrió un error inesperado. Inténtalo de nuevo.', 'danger');
        console.error(err);
      })
      .finally(function () {
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.innerHTML = originalBtnText;
        }
      });
  });
})();

// Smooth scroll para enlaces de ancla internos
(function () {
  function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }

  function smoothScrollTo(targetY, duration) {
    var startY = window.pageYOffset;
    var diff = targetY - startY;
    var startTime = null;

    function step(timestamp) {
      if (!startTime) startTime = timestamp;
      var elapsed = timestamp - startTime;
      var progress = Math.min(elapsed / duration, 1);
      window.scrollTo(0, startY + diff * easeInOutCubic(progress));
      if (progress < 1) {
        window.requestAnimationFrame(step);
      }
    }

    window.requestAnimationFrame(step);
  }

  document.addEventListener('click', function (e) {
    var link = e.target.closest('a[href*="#"]');
    if (!link) return;

    var href = link.getAttribute('href');
    var hashIndex = href.indexOf('#');
    if (hashIndex === -1) return;

    var hash = href.slice(hashIndex);
    var path = href.slice(0, hashIndex);
    if (path && path !== '/' && path !== window.location.pathname) return;

    var target = document.querySelector(hash);
    if (!target) return;

    e.preventDefault();

    if (history.pushState) {
      history.pushState(null, null, hash);
    }

    var navOffset = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--app-nav-offset')) || 72;
    var targetY = target.getBoundingClientRect().top + window.pageYOffset - navOffset - 12;

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      window.scrollTo(0, targetY);
    } else {
      smoothScrollTo(targetY, 720);
    }
  });
})();

// Estado de floating labels con soporte para autocompletado
(function () {
  var inputs = document.querySelectorAll('.form-field-wrapper .form-control');
  if (!inputs.length) return;

  function isAutofilled(input) {
    try {
      return input.matches(':-webkit-autofill') || input.matches(':autofill');
    } catch (e) {
      return false;
    }
  }

  function syncState(input) {
    if ((input.value && input.value.trim() !== '') || isAutofilled(input)) {
      input.classList.add('is-filled');
    } else {
      input.classList.remove('is-filled');
    }
  }

  function syncAll() {
    inputs.forEach(syncState);
  }

  inputs.forEach(function (input) {
    syncState(input);
    input.addEventListener('input', function () { syncState(input); });
    input.addEventListener('change', function () { syncState(input); });
    input.addEventListener('blur', function () { syncState(input); });
    input.addEventListener('focus', function () { syncState(input); });
    input.addEventListener('animationstart', function (e) {
      if (e.animationName === 'onAutoFillStart') {
        input.classList.add('is-filled');
      } else if (e.animationName === 'onAutoFillCancel') {
        syncState(input);
      }
    });
  });

  window.addEventListener('load', syncAll);
  setTimeout(syncAll, 100);
  setTimeout(syncAll, 500);

  var form = document.querySelector('.form-modern');
  if (form) {
    form.addEventListener('reset', function () {
      setTimeout(syncAll, 0);
    });
  }
})();
