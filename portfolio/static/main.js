// Efecto typing en el hero con velocidad variable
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
        // Pause at full word to let reader digest
        setTimeout(tick, 2200);
        return;
      }
      // Dynamic natural typing speed range
      var typingSpeed = 60 + Math.random() * 50;
      setTimeout(tick, typingSpeed);
    } else {
      charIndex--;
      el.textContent = current.slice(0, charIndex);
      if (charIndex === 0) {
        deleting = false;
        roleIndex = (roleIndex + 1) % roles.length;
        // Pause before typing next word
        setTimeout(tick, 400);
        return;
      }
      // Slightly faster deleting speed
      setTimeout(tick, 35);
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

// Filtro de skills / pilares por categoría
(function () {
  var filters = document.querySelectorAll('.skill-filter');
  var items = document.querySelectorAll('.skill-item, .pillar-item');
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

// Throttled Spotlight en las cards de skills usando requestAnimationFrame
(function () {
  if (window.matchMedia('(hover: none)').matches) return;

  var boxes = document.querySelectorAll('.skill-box');
  boxes.forEach(function (box) {
    var ticking = false;

    box.addEventListener('mousemove', function (e) {
      if (!ticking) {
        window.requestAnimationFrame(function () {
          var rect = box.getBoundingClientRect();
          var x = e.clientX - rect.left;
          var y = e.clientY - rect.top;

          box.style.setProperty('--mx', x + 'px');
          box.style.setProperty('--my', y + 'px');
          ticking = false;
        });
        ticking = true;
      }
    });
  });
})();

// Dynamic contact form handling with Fetch API and Bootstrap Toasts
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

    // Clear previous validation errors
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
              var errorDiv = form.querySelector('#error-id_' + fieldName);
              if (!errorDiv) {
                errorDiv = form.querySelector('#error-' + input.id);
              }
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

// ================================================================
// R2: Enhanced Smooth Scroll with custom easing
// ================================================================
(function () {
  // Custom easeInOutCubic for buttery-smooth feel
  function easeInOutCubic(t) {
    return t < 0.5
      ? 4 * t * t * t
      : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }

  function smoothScrollTo(targetY, duration) {
    var startY = window.pageYOffset;
    var diff = targetY - startY;
    var startTime = null;

    function step(timestamp) {
      if (!startTime) startTime = timestamp;
      var elapsed = timestamp - startTime;
      var progress = Math.min(elapsed / duration, 1);
      var easedProgress = easeInOutCubic(progress);

      window.scrollTo(0, startY + diff * easedProgress);

      if (progress < 1) {
        window.requestAnimationFrame(step);
      }
    }

    window.requestAnimationFrame(step);
  }

  // Intercept anchor link clicks
  document.addEventListener('click', function (e) {
    var link = e.target.closest('a[href*="#"]');
    if (!link) return;

    var href = link.getAttribute('href');
    // Handle both /#section and #section
    var hashIndex = href.indexOf('#');
    if (hashIndex === -1) return;

    var hash = href.slice(hashIndex);
    var path = href.slice(0, hashIndex);

    // Only intercept if the link targets the current page
    if (path && path !== '/' && path !== window.location.pathname) return;

    var target = document.querySelector(hash);
    if (!target) return;

    e.preventDefault();

    // Update URL without scrolling
    if (history.pushState) {
      history.pushState(null, null, hash);
    }

    // Calculate offset accounting for fixed navbar
    var navOffset = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--app-nav-offset')) || 76;
    var targetRect = target.getBoundingClientRect();
    var targetY = targetRect.top + window.pageYOffset - navOffset - 16;

    // Use native smooth scroll if prefers-reduced-motion, otherwise custom easing
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      window.scrollTo(0, targetY);
    } else {
      smoothScrollTo(targetY, 900);
    }
  });
})();

// ================================================================
// R3: Subtle Floating Particles — Hero Background
// ================================================================
(function () {
  var heroSection = document.querySelector('.hero-section');
  if (!heroSection) return;

  // Respect reduced motion
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  // Create canvas
  var canvas = document.createElement('canvas');
  canvas.className = 'hero-particles-canvas';
  canvas.setAttribute('aria-hidden', 'true');
  heroSection.insertBefore(canvas, heroSection.firstChild);

  var ctx = canvas.getContext('2d');
  var particles = [];
  var mouseX = -1000;
  var mouseY = -1000;
  var rafId = null;
  var PARTICLE_COUNT = 40;
  var CONNECTION_DISTANCE = 120;
  var MOUSE_RADIUS = 160;

  function resize() {
    canvas.width = heroSection.offsetWidth;
    canvas.height = heroSection.offsetHeight;
  }

  function getParticleColor() {
    // Read the current theme to use appropriate color
    var isDark = document.documentElement.getAttribute('data-bs-theme') === 'dark';
    return isDark
      ? 'rgba(96, 165, 250, '  // blue-400
      : 'rgba(37, 99, 235, ';  // blue-600
  }

  function createParticle() {
    return {
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      vx: (Math.random() - 0.5) * 0.3,
      vy: (Math.random() - 0.5) * 0.3,
      radius: Math.random() * 1.5 + 0.5
    };
  }

  function init() {
    resize();
    particles = [];
    for (var i = 0; i < PARTICLE_COUNT; i++) {
      particles.push(createParticle());
    }
  }

  function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    var colorBase = getParticleColor();

    // Draw connections
    for (var i = 0; i < particles.length; i++) {
      for (var j = i + 1; j < particles.length; j++) {
        var dx = particles[i].x - particles[j].x;
        var dy = particles[i].y - particles[j].y;
        var dist = Math.sqrt(dx * dx + dy * dy);

        if (dist < CONNECTION_DISTANCE) {
          var opacity = (1 - dist / CONNECTION_DISTANCE) * 0.15;
          ctx.beginPath();
          ctx.strokeStyle = colorBase + opacity + ')';
          ctx.lineWidth = 0.5;
          ctx.moveTo(particles[i].x, particles[i].y);
          ctx.lineTo(particles[j].x, particles[j].y);
          ctx.stroke();
        }
      }

      // Mouse connection
      var mx = particles[i].x - mouseX;
      var my = particles[i].y - mouseY;
      var mDist = Math.sqrt(mx * mx + my * my);
      if (mDist < MOUSE_RADIUS) {
        var mOpacity = (1 - mDist / MOUSE_RADIUS) * 0.25;
        ctx.beginPath();
        ctx.strokeStyle = colorBase + mOpacity + ')';
        ctx.lineWidth = 0.8;
        ctx.moveTo(particles[i].x, particles[i].y);
        ctx.lineTo(mouseX, mouseY);
        ctx.stroke();
      }
    }

    // Draw particles
    for (var k = 0; k < particles.length; k++) {
      var p = particles[k];
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
      ctx.fillStyle = colorBase + '0.3)';
      ctx.fill();
    }
  }

  function update() {
    for (var i = 0; i < particles.length; i++) {
      var p = particles[i];

      // Gentle mouse repulsion
      var dx = p.x - mouseX;
      var dy = p.y - mouseY;
      var dist = Math.sqrt(dx * dx + dy * dy);
      if (dist < MOUSE_RADIUS && dist > 0) {
        var force = (MOUSE_RADIUS - dist) / MOUSE_RADIUS * 0.02;
        p.vx += (dx / dist) * force;
        p.vy += (dy / dist) * force;
      }

      // Apply velocity with damping
      p.x += p.vx;
      p.y += p.vy;
      p.vx *= 0.99;
      p.vy *= 0.99;

      // Wrap around edges
      if (p.x < 0) p.x = canvas.width;
      if (p.x > canvas.width) p.x = 0;
      if (p.y < 0) p.y = canvas.height;
      if (p.y > canvas.height) p.y = 0;
    }
  }

  function animate() {
    update();
    draw();
    rafId = window.requestAnimationFrame(animate);
  }

  // Track mouse within hero
  var mouseTicking = false;
  heroSection.addEventListener('mousemove', function (e) {
    if (!mouseTicking) {
      window.requestAnimationFrame(function () {
        var rect = heroSection.getBoundingClientRect();
        mouseX = e.clientX - rect.left;
        mouseY = e.clientY - rect.top;
        mouseTicking = false;
      });
      mouseTicking = true;
    }
  });

  heroSection.addEventListener('mouseleave', function () {
    mouseX = -1000;
    mouseY = -1000;
  });

  // Pause when hero is off-screen for performance
  var heroObserver = new IntersectionObserver(function (entries) {
    if (entries[0].isIntersecting) {
      if (!rafId) animate();
    } else {
      if (rafId) {
        cancelAnimationFrame(rafId);
        rafId = null;
      }
    }
  }, { threshold: 0 });

  heroObserver.observe(heroSection);

  // Handle resize
  var resizeTimeout;
  window.addEventListener('resize', function () {
    clearTimeout(resizeTimeout);
    resizeTimeout = setTimeout(function () {
      resize();
    }, 200);
  });

  init();
  animate();
})();

// ================================================================
// R1 (Enhancement): Staggered parallax depth on hero mouse move
// ================================================================
(function () {
  var hero = document.querySelector('.hero-section');
  if (!hero) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (window.matchMedia('(hover: none)').matches) return;

  var avatar = hero.querySelector('.hero-avatar');
  var title = hero.querySelector('.hero-title');
  var lead = hero.querySelector('.hero-lead');

  if (!avatar && !title) return;

  var ticking = false;
  hero.addEventListener('mousemove', function (e) {
    if (!ticking) {
      window.requestAnimationFrame(function () {
        var rect = hero.getBoundingClientRect();
        var centerX = rect.width / 2;
        var centerY = rect.height / 2;
        var offsetX = (e.clientX - rect.left - centerX) / centerX;
        var offsetY = (e.clientY - rect.top - centerY) / centerY;

        // Subtle shift — different layers move at different speeds
        if (avatar) {
          avatar.style.transform = 'translate(' + (offsetX * -8) + 'px, ' + (offsetY * -8) + 'px)';
        }
        if (title) {
          title.style.transform = 'translate(' + (offsetX * 4) + 'px, ' + (offsetY * 3) + 'px)';
        }
        if (lead) {
          lead.style.transform = 'translate(' + (offsetX * 2) + 'px, ' + (offsetY * 2) + 'px)';
        }
        ticking = false;
      });
      ticking = true;
    }
  });

  hero.addEventListener('mouseleave', function () {
    if (avatar) avatar.style.transform = '';
    if (title) title.style.transform = '';
    if (lead) lead.style.transform = '';
  });
})();

// Floating label state helper for R4 Contact Form with browser autofill support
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

  // Synchronize on load and delayed intervals for browser autofill initialization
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
