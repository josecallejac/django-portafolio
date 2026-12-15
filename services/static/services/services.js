(function () {
  var header = document.querySelector('[data-header]');
  var toggle = document.querySelector('[data-menu-toggle]');
  var menu = document.querySelector('[data-menu]');
  var toggleLabel = toggle && toggle.querySelector('.visually-hidden');
  if (!header || !toggle || !menu) return;

  function setMenuState(opening) {
    header.classList.toggle('menu-open', opening);
    toggle.setAttribute('aria-expanded', String(opening));
    if (toggleLabel) toggleLabel.textContent = opening ? 'Cerrar menú' : 'Abrir menú';
  }

  function closeMenu() {
    setMenuState(false);
  }

  toggle.addEventListener('click', function () {
    setMenuState(!header.classList.contains('menu-open'));
  });

  menu.addEventListener('click', function (event) {
    if (event.target.closest('a')) closeMenu();
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') closeMenu();
  });
})();

/* Scrollspy para la navegación principal */
(function () {
  var sections = document.querySelectorAll('[data-nav-section]');
  var navLinks = document.querySelectorAll('.services-nav > a[href^="#"]');
  if (!sections.length || !navLinks.length || !('IntersectionObserver' in window)) return;

  var linkById = {};
  navLinks.forEach(function (link) {
    var id = link.getAttribute('href').slice(1);
    linkById[id] = link;
  });

  function setActive(id) {
    navLinks.forEach(function (link) {
      var active = link === linkById[id];
      link.classList.toggle('is-active', active);
      if (active) {
        link.setAttribute('aria-current', 'location');
      } else {
        link.removeAttribute('aria-current');
      }
    });
  }

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        setActive(entry.target.getAttribute('data-nav-section'));
      }
    });
  }, { rootMargin: '-28% 0px -58% 0px', threshold: 0.01 });

  sections.forEach(function (section) { observer.observe(section); });
})();

/* Simulador en vivo de portada + Armador interactivo conectado a #contacto y mailto */
(function () {
  var state = {
    businessName: '',
    offer: null,
    extras: [],
    maintenance: { slug: 'none', name: 'Sin mantención mensual', price: '' },
    interacted: false,
    dockDismissed: false
  };

  function slugifyDomain(text) {
    var clean = text
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '')
      .slice(0, 22);
    return clean ? clean + '.cl' : '';
  }

  /* 1. Simulador multi-rubro en portada */
  var previewRoot = document.querySelector('[data-phone-preview]');
  var presetsNode = document.getElementById('preview-presets-data');
  var presets = [];
  if (presetsNode) {
    try {
      presets = JSON.parse(presetsNode.textContent || '[]');
    } catch (_err) {
      presets = [];
    }
  }

  if (previewRoot && presets.length) {
    var presetBtns = previewRoot.querySelectorAll('[data-sim-preset]');
    var nameInput = previewRoot.querySelector('[data-sim-name]');
    var titleEl = previewRoot.querySelector('[data-sim-title]');
    var metaEl = previewRoot.querySelector('[data-sim-meta]');
    var domainEl = previewRoot.querySelector('[data-sim-domain]');
    var qrHintEl = previewRoot.querySelector('[data-sim-qr-hint]');
    var servicesWrap = previewRoot.querySelector('[data-sim-services]');
    var outputEl = previewRoot.querySelector('[data-preview-output]');
    var bubbleEl = outputEl && outputEl.parentElement;

    var currentPreset = presets[0];
    var currentService = currentPreset.services[0].name;

    function updatePreviewBubble() {
      if (!outputEl) return;
      var activeName = state.businessName || currentPreset.shop_name;
      outputEl.textContent = '«Hola, vi ' + activeName + ' por el QR y quiero consultar por: ' + currentService + '.»';
      if (bubbleEl) {
        bubbleEl.classList.remove('is-updated');
        void bubbleEl.offsetWidth;
        bubbleEl.classList.add('is-updated');
        window.setTimeout(function () { bubbleEl.classList.remove('is-updated'); }, 220);
      }
    }

    function updateShopIdentity() {
      var activeName = state.businessName || currentPreset.shop_name;
      if (titleEl) titleEl.textContent = activeName;
      if (domainEl) domainEl.textContent = state.businessName ? (slugifyDomain(state.businessName) || currentPreset.domain) : currentPreset.domain;
      if (metaEl) metaEl.textContent = currentPreset.meta;
      if (qrHintEl) qrHintEl.textContent = state.businessName ? ('Código QR de ' + state.businessName) : currentPreset.qr_hint;
      updatePreviewBubble();
    }

    function bindServiceButtons() {
      if (!servicesWrap) return;
      var buttons = servicesWrap.querySelectorAll('[data-preview-service]');
      buttons.forEach(function (button) {
        button.addEventListener('click', function () {
          currentService = button.getAttribute('data-preview-service') || currentService;
          buttons.forEach(function (item) {
            var active = item === button;
            item.classList.toggle('is-active', active);
            item.setAttribute('aria-pressed', String(active));
          });
          updatePreviewBubble();
        });
      });
    }

    function renderPreset(presetId) {
      var match = presets.find(function (p) { return p.id === presetId; }) || presets[0];
      currentPreset = match;
      currentService = match.services[0].name;

      presetBtns.forEach(function (btn) {
        var active = btn.getAttribute('data-sim-preset') === match.id;
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-pressed', String(active));
      });

      if (servicesWrap) {
        servicesWrap.innerHTML = '';
        match.services.forEach(function (svc, idx) {
          var btn = document.createElement('button');
          btn.type = 'button';
          btn.className = 'phone-service-item' + (idx === 0 ? ' is-active' : '');
          btn.setAttribute('data-preview-service', svc.name);
          btn.setAttribute('aria-pressed', String(idx === 0));

          var nameSpan = document.createElement('span');
          nameSpan.textContent = svc.name;
          var tagSpan = document.createElement('span');
          tagSpan.className = 'phone-service-tag';
          tagSpan.textContent = svc.tag;

          btn.appendChild(nameSpan);
          btn.appendChild(tagSpan);
          servicesWrap.appendChild(btn);
        });
        bindServiceButtons();
      }

      updateShopIdentity();
    }

    presetBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        renderPreset(btn.getAttribute('data-sim-preset'));
      });
    });

    if (nameInput) {
      nameInput.addEventListener('input', function () {
        state.businessName = nameInput.value.trim();
        updateShopIdentity();
        syncQuoteUI();
      });
    }

    bindServiceButtons();
  }

  /* 2. Armador interactivo de consulta (Oferta + Extras + Mantención opcional) */
  var contactSection = document.getElementById('contacto');
  var contactEmail = (contactSection && contactSection.getAttribute('data-contact-email')) || 'contacto@josecalleja.dev';
  var defaultSubject = (contactSection && contactSection.getAttribute('data-default-subject')) || 'Cotización de página web';
  var defaultBody = (contactSection && contactSection.getAttribute('data-default-body')) || '';

  var offerButtons = document.querySelectorAll('[data-select-offer]');
  var quickQuoteLinks = document.querySelectorAll('[data-quick-quote]');
  var extraButtons = document.querySelectorAll('[data-toggle-extra]');
  var extrasStatus = document.querySelector('[data-extras-status]');
  var maintenanceButtons = document.querySelectorAll('[data-select-maintenance]');
  var maintenanceStatus = document.querySelector('[data-maintenance-status]');
  var dock = document.querySelector('[data-quote-dock]');
  var dockText = document.querySelector('[data-quote-dock-text]');
  var applyQuoteBtn = document.querySelector('[data-apply-quote]');
  var dismissDockBtn = document.querySelector('[data-dismiss-dock]');
  var summaryCard = document.querySelector('[data-contact-summary]');
  var summaryList = document.querySelector('[data-contact-summary-list]');
  var clearQuoteBtn = document.querySelector('[data-clear-quote]');
  var dynamicMailtos = document.querySelectorAll('[data-dynamic-mailto]');
  var prefillNotice = document.querySelector('[data-form-prefill-notice]');
  var formCard = document.querySelector('.contact-form-card');
  var form = document.querySelector('[data-contact-form]');

  function hasAnySelection() {
    return Boolean(
      state.offer ||
      state.extras.length > 0 ||
      state.maintenance.slug !== 'none' ||
      state.businessName
    );
  }

  function buildSummaryMessage() {
    if (!hasAnySelection()) return defaultBody;
    var lines = [];
    if (state.businessName) {
      lines.push('Hola, José. Tengo el negocio "' + state.businessName + '" y quiero cotizar una web.');
    } else {
      lines.push('Hola, José. Quiero cotizar una web para mi negocio.');
    }
    if (state.offer) {
      lines.push('- Opción base: ' + state.offer.title + ' (' + state.offer.price + ').');
    }
    if (state.maintenance.slug !== 'none') {
      lines.push('- Mantención mensual opcional: ' + state.maintenance.name + ' (' + state.maintenance.price + ').');
    } else if (state.offer) {
      lines.push('- Mantención mensual: por ahora solo puesta en marcha (sin mantención mensual).');
    }
    if (state.extras.length) {
      lines.push('- Funcionalidades a cotizar aparte: ' + state.extras.join(', ') + '.');
    }
    lines.push('¿Podemos revisar opciones y alcance?');
    return lines.join('\n');
  }

  function buildMailtoHref() {
    var subject = state.offer ? ('Cotización: ' + state.offer.title) : defaultSubject;
    var body = buildSummaryMessage();
    return 'mailto:' + contactEmail + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
  }

  function buildDockLine() {
    var parts = [];
    if (state.businessName) parts.push(state.businessName);
    if (state.offer) parts.push(state.offer.title + ' (' + state.offer.price + ')');
    if (state.maintenance.slug !== 'none') {
      parts.push(state.maintenance.name + ' (' + state.maintenance.price + ')');
    } else if (state.offer) {
      parts.push('Sin mantención mensual');
    }
    if (state.extras.length) {
      parts.push(state.extras.length === 1 ? '1 extra a cotizar aparte' : (state.extras.length + ' extras a cotizar aparte'));
    }
    return parts.join(' · ');
  }

  function syncQuoteUI() {
    offerButtons.forEach(function (btn) {
      var slug = btn.getAttribute('data-select-offer');
      var selected = Boolean(state.offer && state.offer.slug === slug);
      btn.setAttribute('aria-pressed', String(selected));
      var label = btn.querySelector('[data-select-label]');
      if (label) label.textContent = selected ? 'Opción elegida' : 'Elegir esta opción';
      var card = document.querySelector('[data-offer-card="' + slug + '"]');
      if (card) card.classList.toggle('is-selected', selected);
    });

    extraButtons.forEach(function (btn) {
      var name = btn.getAttribute('data-toggle-extra');
      var active = state.extras.indexOf(name) !== -1;
      btn.setAttribute('aria-pressed', String(active));
    });
    if (extrasStatus) {
      if (!state.extras.length) {
        extrasStatus.textContent = 'Ninguna funcionalidad adicional marcada aún.';
      } else if (state.extras.length === 1) {
        extrasStatus.textContent = '1 funcionalidad marcada para cotizar aparte: ' + state.extras[0] + '.';
      } else {
        extrasStatus.textContent = state.extras.length + ' funcionalidades marcadas para cotizar aparte.';
      }
    }

    maintenanceButtons.forEach(function (btn) {
      var slug = btn.getAttribute('data-select-maintenance');
      var selected = state.maintenance.slug === slug;
      btn.setAttribute('aria-pressed', String(selected));
      btn.classList.toggle('is-selected', selected);
      var lbl = btn.querySelector('[data-maintenance-btn-label]');
      if (lbl) lbl.textContent = selected ? 'Incluida en tu resumen' : 'Agregar a mi consulta';
      if (slug !== 'none') {
        var card = document.querySelector('[data-maintenance-card="' + slug + '"]');
        if (card) card.classList.toggle('is-selected', selected);
      }
    });
    if (maintenanceStatus) {
      maintenanceStatus.textContent = state.maintenance.slug === 'none'
        ? 'Opcional · Seleccionado: sin mantención mensual'
        : ('Seleccionado: ' + state.maintenance.name + ' (' + state.maintenance.price + ')');
    }

    var mailtoHref = buildMailtoHref();
    dynamicMailtos.forEach(function (link) { link.setAttribute('href', mailtoHref); });

    var activeSelection = hasAnySelection();
    if (summaryCard && summaryList) {
      summaryCard.hidden = !activeSelection;
      summaryList.innerHTML = '';
      if (activeSelection) {
        var rows = [];
        if (state.businessName) rows.push(['Negocio', state.businessName]);
        if (state.offer) rows.push(['Base', state.offer.title + ' (' + state.offer.price + ')']);
        rows.push([
          'Mantención mensual',
          state.maintenance.slug === 'none'
            ? 'Sin mantención mensual (opcional)'
            : (state.maintenance.name + ' · ' + state.maintenance.price)
        ]);
        if (state.extras.length) {
          rows.push(['A cotizar aparte', state.extras.join(', ')]);
        }
        rows.forEach(function (pair) {
          var li = document.createElement('li');
          var strong = document.createElement('strong');
          strong.textContent = pair[0] + ': ';
          li.appendChild(strong);
          li.appendChild(document.createTextNode(pair[1]));
          summaryList.appendChild(li);
        });
      }
    }

    var showDock = state.interacted && activeSelection && !state.dockDismissed;
    if (dock && dockText) {
      dock.hidden = !showDock;
      dockText.textContent = buildDockLine();
      document.body.classList.toggle('has-quote-dock', showDock);
    }
  }

  function applySelectionToForm(shouldScroll) {
    if (form) {
      var businessField = form.querySelector('[name="business"]');
      var serviceField = form.querySelector('[name="service"]');
      var ideaField = form.querySelector('[name="idea"]');

      if (businessField && state.businessName) {
        businessField.value = state.businessName;
      }
      if (serviceField) {
        if (state.offer && state.offer.formValue) {
          serviceField.value = state.offer.formValue;
        } else if (state.maintenance.slug !== 'none') {
          serviceField.value = 'mantencion';
        } else if (state.extras.length) {
          serviceField.value = 'web-funcionalidades';
        }
      }
      if (ideaField && hasAnySelection()) {
        ideaField.value = buildSummaryMessage();
      }
      if (prefillNotice) prefillNotice.hidden = !hasAnySelection();
      if (formCard) {
        formCard.classList.add('is-highlighted');
        window.setTimeout(function () { formCard.classList.remove('is-highlighted'); }, 1500);
      }
    }

    if (shouldScroll && contactSection) {
      contactSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
      var nameField = form && form.querySelector('[name="name"]');
      if (nameField && !nameField.value) {
        window.setTimeout(function () { nameField.focus({ preventScroll: true }); }, 420);
      }
    }
  }

  offerButtons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var slug = btn.getAttribute('data-select-offer');
      if (state.offer && state.offer.slug === slug) {
        state.offer = null;
      } else {
        state.offer = {
          slug: slug,
          title: btn.getAttribute('data-offer-title') || '',
          price: btn.getAttribute('data-offer-price') || '',
          formValue: btn.getAttribute('data-offer-form-value') || 'pagina-web'
        };
      }
      state.interacted = true;
      state.dockDismissed = false;
      syncQuoteUI();
    });
  });

  quickQuoteLinks.forEach(function (link) {
    link.addEventListener('click', function (event) {
      var slug = link.getAttribute('data-quick-quote');
      var matchingBtn = document.querySelector('[data-select-offer="' + slug + '"]');
      if (matchingBtn) {
        state.offer = {
          slug: slug,
          title: matchingBtn.getAttribute('data-offer-title') || '',
          price: matchingBtn.getAttribute('data-offer-price') || '',
          formValue: matchingBtn.getAttribute('data-offer-form-value') || 'pagina-web'
        };
        state.interacted = true;
        state.dockDismissed = true;
        syncQuoteUI();
        event.preventDefault();
        applySelectionToForm(true);
      }
    });
  });

  extraButtons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var label = btn.getAttribute('data-toggle-extra');
      var index = state.extras.indexOf(label);
      if (index === -1) {
        state.extras.push(label);
      } else {
        state.extras.splice(index, 1);
      }
      state.interacted = true;
      state.dockDismissed = false;
      syncQuoteUI();
    });
  });

  maintenanceButtons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var slug = btn.getAttribute('data-select-maintenance') || 'none';
      if (slug !== 'none' && state.maintenance.slug === slug) {
        state.maintenance = { slug: 'none', name: 'Sin mantención mensual', price: '' };
      } else {
        state.maintenance = {
          slug: slug,
          name: btn.getAttribute('data-maintenance-name') || 'Sin mantención mensual',
          price: btn.getAttribute('data-maintenance-price') || ''
        };
      }
      state.interacted = true;
      state.dockDismissed = false;
      syncQuoteUI();
    });
  });

  if (applyQuoteBtn) {
    applyQuoteBtn.addEventListener('click', function () {
      state.dockDismissed = true;
      syncQuoteUI();
      applySelectionToForm(true);
    });
  }

  if (dismissDockBtn) {
    dismissDockBtn.addEventListener('click', function () {
      state.dockDismissed = true;
      syncQuoteUI();
    });
  }

  if (clearQuoteBtn) {
    clearQuoteBtn.addEventListener('click', function () {
      state.offer = null;
      state.extras = [];
      state.maintenance = { slug: 'none', name: 'Sin mantención mensual', price: '' };
      state.interacted = false;
      state.dockDismissed = false;
      if (prefillNotice) prefillNotice.hidden = true;
      syncQuoteUI();
    });
  }

  syncQuoteUI();
})();

/* Explorador interactivo de Proceso */
(function () {
  var list = document.querySelector('[data-process-explorer]');
  var panel = document.querySelector('[data-process-panel]');
  if (!list || !panel) return;

  var buttons = Array.prototype.slice.call(list.querySelectorAll('[data-process-step]'));
  var titleEl = panel.querySelector('[data-process-panel-title]');
  var textEl = panel.querySelector('[data-process-panel-text]');
  var prevBtn = panel.querySelector('[data-process-prev]');
  var nextBtn = panel.querySelector('[data-process-next]');
  if (!buttons.length) return;

  var activeIdx = 0;

  function showStep(index) {
    activeIdx = (index + buttons.length) % buttons.length;
    var activeBtn = buttons[activeIdx];
    buttons.forEach(function (btn, idx) {
      var active = idx === activeIdx;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', String(active));
    });
    if (titleEl) titleEl.textContent = activeBtn.getAttribute('data-process-title') || '';
    if (textEl) textEl.textContent = activeBtn.getAttribute('data-process-detail') || '';
  }

  buttons.forEach(function (btn, idx) {
    btn.addEventListener('click', function () { showStep(idx); });
  });
  if (prevBtn) prevBtn.addEventListener('click', function () { showStep(activeIdx - 1); });
  if (nextBtn) nextBtn.addEventListener('click', function () { showStep(activeIdx + 1); });
})();

/* Recorrido interactivo paso a paso del caso ilustrativo */
(function () {
  var containers = document.querySelectorAll('[data-case-walkthrough]');
  containers.forEach(function (container) {
    var buttons = Array.prototype.slice.call(container.querySelectorAll('[data-case-step]'));
    var stage = container.querySelector('[data-case-stage]');
    if (!buttons.length || !stage) return;

    var stepEl = stage.querySelector('[data-stage-step]');
    var titleEl = stage.querySelector('[data-stage-title]');
    var captionEl = stage.querySelector('[data-stage-caption]');
    var summaryEl = stage.querySelector('[data-stage-summary]');
    var prevBtn = stage.querySelector('[data-case-prev]');
    var nextBtn = stage.querySelector('[data-case-next]');
    var currentIdx = 0;

    function showScene(index) {
      currentIdx = (index + buttons.length) % buttons.length;
      var activeBtn = buttons[currentIdx];
      buttons.forEach(function (btn, idx) {
        var active = idx === currentIdx;
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-pressed', String(active));
      });
      if (stepEl) stepEl.textContent = activeBtn.getAttribute('data-scene-step') || '';
      if (titleEl) titleEl.textContent = activeBtn.getAttribute('data-scene-title') || '';
      if (captionEl) captionEl.textContent = activeBtn.getAttribute('data-scene-caption') || '';
      if (summaryEl) summaryEl.textContent = activeBtn.getAttribute('data-scene-summary') || '';
    }

    buttons.forEach(function (btn, idx) {
      btn.addEventListener('click', function () { showScene(idx); });
    });
    if (prevBtn) prevBtn.addEventListener('click', function () { showScene(currentIdx - 1); });
    if (nextBtn) nextBtn.addEventListener('click', function () { showScene(currentIdx + 1); });
  });
})();

/* Copiar correo en 1 clic */
(function () {
  var copyBtn = document.querySelector('[data-copy-email]');
  if (!copyBtn) return;
  var label = copyBtn.querySelector('[data-copy-label]');
  var originalText = label ? label.textContent : 'Copiar correo';
  var timer = null;

  function markCopied() {
    copyBtn.classList.add('is-copied');
    if (label) label.textContent = 'Correo copiado';
    window.clearTimeout(timer);
    timer = window.setTimeout(function () {
      copyBtn.classList.remove('is-copied');
      if (label) label.textContent = originalText;
    }, 2200);
  }

  copyBtn.addEventListener('click', function () {
    var email = copyBtn.getAttribute('data-copy-email');
    if (!email) return;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(email).then(markCopied).catch(function () {});
      return;
    }
    var helper = document.createElement('textarea');
    helper.value = email;
    helper.setAttribute('readonly', '');
    helper.style.position = 'fixed';
    helper.style.opacity = '0';
    document.body.appendChild(helper);
    helper.select();
    try {
      document.execCommand('copy');
      markCopied();
    } catch (_err) {
      // Fallback silencioso si el navegador bloquea el portapapeles.
    }
    document.body.removeChild(helper);
  });
})();

/* Aparición progresiva suave */
(function () {
  var elements = document.querySelectorAll('.service-reveal');
  if (!elements.length) return;
  var reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reducedMotion || !('IntersectionObserver' in window)) return;

  document.documentElement.classList.add('js-ready');

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.01, rootMargin: '0px 0px 80px 0px' });

  elements.forEach(function (element) { observer.observe(element); });
})();

/* Formulario AJAX de contacto */
(function () {
  var form = document.querySelector('[data-contact-form]');
  if (!form) return;

  var submit = form.querySelector('[data-submit]');
  var feedback = form.querySelector('[data-form-feedback]');
  var originalLabel = submit ? submit.innerHTML : '';

  function clearFieldError(input) {
    if (!input) return;
    input.classList.remove('is-invalid');
    input.removeAttribute('aria-invalid');
    var name = input.getAttribute('name');
    var msg = name && form.querySelector('[data-error-for="' + name + '"]');
    if (msg) msg.textContent = '';
  }

  form.querySelectorAll('input, select, textarea').forEach(function (field) {
    field.addEventListener('input', function () { clearFieldError(field); });
    field.addEventListener('change', function () { clearFieldError(field); });
  });

  function clearErrors() {
    form.querySelectorAll('.is-invalid').forEach(clearFieldError);
  }

  function showFeedback(message, type) {
    if (!feedback) return;
    feedback.hidden = false;
    feedback.textContent = message;
    feedback.className = 'form-feedback is-' + type;
  }

  function showErrors(errors) {
    Object.keys(errors || {}).forEach(function (fieldName) {
      var input = form.querySelector('[name="' + fieldName + '"]');
      var message = form.querySelector('[data-error-for="' + fieldName + '"]');
      if (input) {
        input.classList.add('is-invalid');
        input.setAttribute('aria-invalid', 'true');
      }
      if (message && errors[fieldName].length) {
        message.textContent = errors[fieldName][0].message;
      }
    });
  }

  form.addEventListener('submit', function (event) {
    if (!form.checkValidity()) return;
    event.preventDefault();
    clearErrors();
    if (feedback) feedback.hidden = true;

    if (submit) {
      submit.disabled = true;
      submit.textContent = 'Enviando solicitud…';
    }

    fetch(form.action, {
      method: 'POST',
      body: new FormData(form),
      headers: { 'X-Requested-With': 'XMLHttpRequest', 'Accept': 'application/json' },
      credentials: 'same-origin'
    })
      .then(function (response) {
        return response.json().catch(function () { return {}; }).then(function (data) {
          return { ok: response.ok, data: data };
        });
      })
      .then(function (result) {
        if (result.ok && result.data.success) {
          form.reset();
          var notice = document.querySelector('[data-form-prefill-notice]');
          if (notice) notice.hidden = true;
          showFeedback(result.data.message || 'Recibí tu consulta. Te responderé pronto.', 'success');
          return;
        }
        showErrors(result.data.errors);
        showFeedback(result.data.message || 'Revisa los campos e inténtalo nuevamente.', 'error');
      })
      .catch(function () {
        showFeedback('No se pudo enviar tu consulta. Inténtalo nuevamente o escríbeme directo por correo.', 'error');
      })
      .finally(function () {
        if (submit) {
          submit.disabled = false;
          submit.innerHTML = originalLabel;
        }
      });
  });
})();
