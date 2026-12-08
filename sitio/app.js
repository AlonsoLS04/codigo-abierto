// Alonso. — web de asesorías (propuesta C). Sin dependencias.
(function () {
  // ── Configuración: completa estos datos antes de publicar ──
  const WHATSAPP = '51948634411';               // número con código de país, sin + ni espacios
  const LINKS_PAGO = { diag: '', guiado: '', mensual: '' }; // links de Mercado Pago, Culqi o Izipay
  const PRECIOS = { diag: '', guiado: '', mensual: '' };    // ej.: 'S/ 250'. Vacío = «A cotizar» y se coordina por WhatsApp
  const NEWSLETTER = 'https://alonsols04.github.io/codigo-abierto/';
  // ────────────────────────────────────────────────────────────

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const html = document.documentElement;
  const reducido = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let lang = localStorage.getItem('al-lang') === 'en' ? 'en' : 'es';
  let paquete = null;

  const P = (id) => PRECIOS[id];
  const paquetes = {
    diag: { es: ['Diagnóstico de datos', P('diag') ? P('diag') + ' (pago único)' : 'A cotizar por WhatsApp'], en: ['Data diagnosis', P('diag') ? P('diag') + ' (one-time)' : 'Quoted on WhatsApp'] },
    guiado: { es: ['Proyecto guiado', P('guiado') ? '50 % de ' + P('guiado') : 'A cotizar por WhatsApp'], en: ['Guided project', P('guiado') ? '50% of ' + P('guiado') : 'Quoted on WhatsApp'] },
    mensual: { es: ['Acompañamiento mensual', P('mensual') ? P('mensual') + ' el primer mes' : 'A cotizar por WhatsApp'], en: ['Monthly advisory', P('mensual') ? P('mensual') + ' for the first month' : 'Quoted on WhatsApp'] }
  };
  const precioCarta = (id) => P(id) ? P(id) + (id === 'mensual' ? (lang === 'es' ? ' / mes' : ' / mo') : '') : (lang === 'es' ? 'A cotizar' : 'Quote');
  const recs = {
    datos: { es: ['Análisis de datos', 'informe + 3 hallazgos'], en: ['Data analysis', 'report + 3 findings'], fn: 'diagnostico', id: 'diag' },
    tablero: { es: ['Tablero de datos', 'tablero conectado'], en: ['Data dashboard', 'connected dashboard'], fn: 'proyecto_guiado', id: 'guiado' },
    auto: { es: ['Automatización', 'flujo que corre solo'], en: ['Automation', 'a flow that runs itself'], fn: 'proyecto_guiado', id: 'guiado' },
    mejora: { es: ['Acompañamiento', 'una sesión por semana'], en: ['Ongoing advisory', 'one session a week'], fn: 'acompanamiento', id: 'mensual' }
  };
  const orden = Object.keys(recs);
  let need = 'datos';

  const proyectos = [
    { cifra: '7:00', unidad: { es: 'cada lunes, en automático', en: 'every Monday, on autopilot' }, propio: true, cliente: 'Código Abierto', estado: { es: 'En producción · proyecto propio', en: 'In production · own project' }, gris: false,
      h: { es: 'Un newsletter que se escribe solo', en: 'A newsletter that writes itself' },
      p: { es: 'Lee fuentes RSS, Gemini redacta la edición, GitHub Actions la publica y Buttondown la envía cada lunes a las 7:00. Sin servidor.', en: 'It reads RSS sources, Gemini drafts the issue, GitHub Actions publishes it and Buttondown sends it every Monday at 7:00. No server.' },
      tags: ['Python', 'Gemini', 'GitHub Actions', 'Buttondown'] },
    // Completa y cambia listo a true para mostrarlo
    { listo: false, propio: true, cifra: '[XX]', unidad: { es: '[métrica]', en: '[metric]' }, cliente: 'Vuelto', estado: { es: 'Proyecto propio', en: 'Own project' }, gris: false,
      h: { es: 'Vuelto', en: 'Vuelto' },
      p: { es: '[Qué resuelve Vuelto y para quién, en una línea.]', en: '[What Vuelto solves and for whom, in one line.]' },
      tags: ['[Tecnología]'] },
    { listo: false, propio: false, cifra: 'XX %', unidad: { es: 'menos tiempo en reportes', en: 'less time on reports' }, cliente: '[Tu primer cliente]*', estado: { es: 'Espacio reservado', en: 'Reserved' }, gris: true,
      h: { es: 'Reporte semanal de ventas, automatizado', en: 'Weekly sales report, automated' },
      p: { es: 'Empresa, problema, qué se entregó y qué mejoró. Solo con permiso del cliente.', en: 'Company, problem, what was delivered and what improved. Only with the client’s permission.' },
      tags: ['Excel', 'SQL'] }
  ].filter((p) => p.listo !== false);
  let pi = 0;
  if (proyectos.length < 2) $$('#imp-prev, #imp-next, .puntos').forEach((el) => { el.hidden = true; });

  // WhatsApp con mensaje ya escrito
  const waUrl = (texto) => 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(texto);
  const msgs = {
    general: { es: 'Hola Alonso, vi tu web y quiero conversar sobre datos o automatización.', en: 'Hi Alonso, I saw your site and would like to talk about data or automation.' },
    llamada: { es: 'Hola Alonso, quiero agendar la llamada gratuita de 20 minutos.', en: 'Hi Alonso, I would like to book the free 20-minute call.' }
  };
  function pintarWa() {
    $$('[data-wa]').forEach((a) => { a.href = waUrl(msgs[a.dataset.wa][lang]); a.target = '_blank'; a.rel = 'noopener'; });
    const p = paquete ? paquetes[paquete][lang][0] : '';
    const nombre = $('#brief-nombre').value.trim(), caso = $('#brief-caso').value.trim();
    const texto = lang === 'es'
      ? `Hola Alonso, quiero reservar «${p}».` + (nombre ? `\nSoy: ${nombre}` : '') + (caso ? `\nQuiero resolver: ${caso}` : '')
      : `Hi Alonso, I want to book «${p}».` + (nombre ? `\nI am: ${nombre}` : '') + (caso ? `\nI want to solve: ${caso}` : '');
    const wa = $('#wa-checkout'); wa.href = waUrl(texto); wa.target = '_blank'; wa.rel = 'noopener';
    const pago = $('#pagar-link'), link = paquete && LINKS_PAGO[paquete];
    pago.href = link || waUrl(texto + (lang === 'es' ? '\nQuiero pagar con tarjeta, ¿me envías el link?' : '\nI want to pay by card, can you send me the link?'));
    pago.target = '_blank'; pago.rel = 'noopener';
    pago.hidden = !link; // sin link de pago, solo WhatsApp
  }
  ['#brief-nombre', '#brief-caso'].forEach((s) => $(s).addEventListener('input', pintarWa));

  // Idioma
  function aplicarIdioma() {
    html.lang = lang;
    $$('[data-es]').forEach((el) => { el.textContent = el.dataset[lang]; });
    $$('[data-es-label]').forEach((el) => el.setAttribute('aria-label', el.dataset[lang + 'Label']));
    $$('.idioma button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.lang === lang)));
    $('#imp-titulo').textContent = lang === 'es' ? 'Impacto' : 'Impact';
    pintarRec(false); pintarPaquete(); pintarProyecto(false); pintarWa(); pintarTema(); marcarExternos();
  }
  $$('.idioma button').forEach((b) => b.addEventListener('click', () => { lang = b.dataset.lang; localStorage.setItem('al-lang', lang); aplicarIdioma(); }));

  // Tema claro / oscuro
  function pintarTema() {
    const oscuro = html.dataset.tema === 'oscuro';
    $('#tema').setAttribute('aria-label', oscuro ? (lang === 'es' ? 'Cambiar a modo claro' : 'Switch to light mode') : (lang === 'es' ? 'Cambiar a modo oscuro' : 'Switch to dark mode'));
    $('meta[name=theme-color]').content = oscuro ? '#171717' : '#EDEDED';
  }
  $('#tema').addEventListener('click', () => { html.dataset.tema = html.dataset.tema === 'oscuro' ? 'claro' : 'oscuro'; localStorage.setItem('al-tema', html.dataset.tema); pintarTema(); });

  // Menú móvil
  const ham = $('#hamburguesa'), menu = $('#menu-movil');
  const cerrar = () => { ham.setAttribute('aria-expanded', 'false'); menu.hidden = true; };
  ham.addEventListener('click', () => { const abierto = ham.getAttribute('aria-expanded') === 'true'; ham.setAttribute('aria-expanded', String(!abierto)); menu.hidden = abierto; });
  $$('#menu-movil a').forEach((a) => a.addEventListener('click', cerrar));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !menu.hidden) { cerrar(); ham.focus(); } });

  // Recomendador
  function pintarRec(animar) {
    const r = recs[need];
    $('#rec-servicio').textContent = r[lang][0]; $('#rec-entrega').textContent = r[lang][1]; $('#rec-paquete').textContent = r.fn;
    $('#rec-pos').textContent = orden.indexOf(need) + 1;
    const dur = { diag: ['90 min', '90 min'], guiado: ['4 semanas', '4 weeks'], mensual: ['Mensual', 'Monthly'] }[r.id];
    $('#rec-dur').textContent = dur[lang === 'es' ? 0 : 1]; $('#rec-nombre').textContent = paquetes[r.id][lang][0];
    $$('.chip').forEach((c) => c.setAttribute('aria-pressed', String(c.dataset.need === need)));
    if (animar) { const c = $('.codigo'); c.classList.remove('cambia'); void c.offsetWidth; c.classList.add('cambia'); }
  }
  $$('.chip').forEach((c) => c.addEventListener('click', () => { need = c.dataset.need; pintarRec(true); }));
  $('#rec-ir').addEventListener('click', () => elegir(recs[need].id, false));

  // Proyectos (tarjeta Impacto)
  const puntos = $('.puntos');
  proyectos.forEach((p, i) => {
    const b = document.createElement('button'); b.type = 'button'; b.setAttribute('role', 'tab');
    b.setAttribute('aria-label', p.cliente); b.className = 'punto'; b.addEventListener('click', () => { pi = i; pintarProyecto(true); });
    puntos.appendChild(b);
  });
  function pintarProyecto(animar) {
    const p = proyectos[pi];
    const cifra = $('#imp-cifra');
    if (animar && typeof p.cifra === 'number' && !reducido) contar(cifra, p.cifra); else cifra.textContent = p.cifra;
    $('#imp-unidad').textContent = p.unidad[lang];
    $('#imp-cliente').textContent = p.cliente;
    $('#imp-etiqueta').textContent = p.propio ? (lang === 'es' ? 'proyecto:' : 'project:') : (lang === 'es' ? 'cliente:' : 'client:');
    const est = $('#imp-estado'); est.textContent = p.estado[lang]; est.classList.toggle('gris-e', p.gris);
    $('#imp-h').textContent = p.h[lang]; $('#imp-p').textContent = p.p[lang];
    $('#imp-tags').innerHTML = ''; p.tags.forEach((t) => { const s = document.createElement('span'); s.textContent = t; $('#imp-tags').appendChild(s); });
    $$('button', puntos).forEach((b, i) => b.setAttribute('aria-current', String(i === pi)));
    if (animar) { const t = $('.impacto-texto'); t.classList.remove('cambia'); void t.offsetWidth; t.classList.add('cambia'); }
  }
  $('#imp-prev').addEventListener('click', () => { pi = (pi + proyectos.length - 1) % proyectos.length; pintarProyecto(true); });
  $('#imp-next').addEventListener('click', () => { pi = (pi + 1) % proyectos.length; pintarProyecto(true); });

  // Asesorías: carta + ticket
  function pintarPaquete() {
    $$('.opcion').forEach((o, i) => { o.setAttribute('aria-checked', String(o.dataset.id === paquete)); o.tabIndex = (paquete ? o.dataset.id === paquete : i === 0) ? 0 : -1; $('.opcion-precio', o).textContent = precioCarta(o.dataset.id); });
    $$('.pasos li').forEach((li) => li.classList.toggle('activo', +li.dataset.paso <= (paquete ? 2 : 1)));
    if (paquete) { $('#res-paquete').textContent = paquetes[paquete][lang][0]; $('#res-hoy').textContent = paquetes[paquete][lang][1]; }
  }
  function elegir(id, enfocar) {
    paquete = id; const t = $('#ticket');
    if ($('#ticket-lleno').hidden) { $('#ticket-lleno').hidden = false; $('#ticket-vacio').hidden = true; $('#ticket-cerrar').hidden = false; t.classList.add('listo', 'entra'); }
    pintarPaquete(); pintarWa();
    if (enfocar && matchMedia('(max-width: 960px)').matches) setTimeout(() => { t.scrollIntoView({ behavior: reducido ? 'auto' : 'smooth', block: 'start' }); $('#brief-nombre').focus({ preventScroll: true }); }, 60);
  }
  function vaciar() {
    paquete = null; const t = $('#ticket');
    $('#ticket-lleno').hidden = true; $('#ticket-vacio').hidden = false; $('#ticket-cerrar').hidden = true;
    t.classList.remove('listo', 'entra');
    pintarPaquete(); $('.opcion').focus({ preventScroll: !matchMedia('(max-width: 960px)').matches });
  }
  $('#ticket-cerrar').addEventListener('click', vaciar);
  // Clic en la asesoría ya elegida = quitarla
  $$('.opcion').forEach((o) => o.addEventListener('click', () => (o.dataset.id === paquete ? vaciar() : elegir(o.dataset.id, true))));
  $('.carta').addEventListener('keydown', (e) => {
    const ops = $$('.opcion'), i = ops.indexOf(document.activeElement); if (i < 0) return;
    const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key]; if (!d) return;
    e.preventDefault(); const n = ops[(i + d + ops.length) % ops.length]; elegir(n.dataset.id, false); n.focus();
  });
  ['#pagar-link', '#wa-checkout'].forEach((s) => $(s).addEventListener('click', () => $$('.pasos li').forEach((li) => li.classList.add('activo'))));

  // Suscripción (Buttondown, mismo formulario que el newsletter)
  const RE = /^[^\s@]+@[^\s@]+\.[a-zA-Z]{2,}$/;
  $$('form.form').forEach((f) => {
    const input = $('input[type=email]', f), acepto = $('input[name=acepto]', f), nota = $('.form-nota', f), boton = $('button', f);
    const avisa = (clase, es, en) => { nota.className = 'form-nota ' + clase; nota.textContent = lang === 'es' ? es : en; };
    f.addEventListener('submit', (ev) => {
      ev.preventDefault();
      if (!RE.test((input.value || '').trim())) { input.setAttribute('aria-invalid', 'true'); avisa('err', 'Ingresa un correo válido, por ejemplo: nombre@dominio.com', 'Enter a valid email, for example: name@domain.com'); input.focus(); return; }
      input.removeAttribute('aria-invalid');
      if (acepto && !acepto.checked) { avisa('err', 'Marca la casilla para aceptar recibir el boletín.', 'Tick the box to agree to receive the newsletter.'); acepto.focus(); return; }
      boton.disabled = true; avisa('', 'Enviando…', 'Sending…');
      fetch(f.action, { method: 'POST', body: new FormData(f), mode: 'no-cors' })
        .then(() => { avisa('listo', '✓ ¡Listo! Revisa tu correo y confirma tu suscripción.', '✓ Done! Check your inbox to confirm.'); f.reset(); })
        .catch(() => avisa('err', 'No pudimos conectar. Revisa tu internet e inténtalo de nuevo.', 'Could not connect. Check your connection and try again.'))
        .then(() => { boton.disabled = false; });
    });
  });

  // Números que se cuentan solos
  function contar(el, fin) {
    const t0 = performance.now();
    const paso = (t) => { const k = Math.min(1, (t - t0) / 1200); el.textContent = Math.round(fin * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(paso); };
    requestAnimationFrame(paso);
  }
  if (!reducido) {
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (!e.isIntersecting) return; io.unobserve(e.target); contar(e.target, +e.target.dataset.contar); }), { threshold: .6 });
    $$('[data-contar]').forEach((el) => { el.textContent = '0'; io.observe(el); });
    const imp = $('#imp-cifra');
    const io2 = new IntersectionObserver((es) => es.forEach((e) => { if (!e.isIntersecting) return; io2.disconnect(); if (typeof proyectos[pi].cifra === 'number') contar(imp, proyectos[pi].cifra); }), { threshold: .6 });
    io2.observe(imp);
  }

  // Enlaces a otros sitios (newsletter, LinkedIn, GitHub): pestaña nueva, así esta web queda abierta detrás
  function marcarExternos() {
    $$('a[href^="http"]').forEach((a) => {
      if (a.hostname === location.hostname || a.href.startsWith('https://wa.me/')) return;
      a.target = '_blank'; a.rel = 'noopener';
      let aviso = $('.aviso-pestana', a);
      if (!aviso) { aviso = document.createElement('span'); aviso.className = 'oculto aviso-pestana'; a.appendChild(aviso); }
      aviso.textContent = lang === 'es' ? ' (se abre en una pestaña nueva)' : ' (opens in a new tab)';
    });
  }

  // Últimas ediciones en vivo desde el newsletter (si falla, quedan las escritas en el HTML)
  fetch(NEWSLETTER + 'index.json', { cache: 'no-cache' }).then((r) => r.ok ? r.json() : Promise.reject()).then((eds) => {
    if (!Array.isArray(eds) || !eds.length) return;
    const ultima = eds[0];
    $('#hero-ed').href = ultima.url_html; $('#hero-ed-num').textContent = '#' + ultima.numero; $('#hero-ed-tit').textContent = ultima.titulo;
    const total = $('#news-total'); total.dataset.contar = eds.length; if (reducido || total.textContent !== '0') total.textContent = eds.length;
    const ul = $('#news-lista'); ul.innerHTML = '';
    eds.slice(0, 3).forEach((e) => {
      const li = document.createElement('li'), a = document.createElement('a'), s = document.createElement('span');
      a.href = e.url_html; s.textContent = '#' + e.numero; a.append(s, document.createTextNode(e.titulo)); li.appendChild(a); ul.appendChild(li);
    });
    marcarExternos();
  }).catch(() => {});

  aplicarIdioma();
})();
