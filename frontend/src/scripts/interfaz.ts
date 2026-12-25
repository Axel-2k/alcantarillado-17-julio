/* Comportamiento compartido de la interfaz.
   Regla general: solo transform, opacity y clip-path; nada se anima si la persona pidió menos movimiento. */
export const sinMovimiento = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const SALIDA = 'cubic-bezier(.23,1,.32,1)';

/** Entrada corta para contenido que acaba de cambiar. El desenfoque une los dos estados. */
export function refrescar(el: Element | null, retraso = 0) {
  if (!el || sinMovimiento()) return;
  el.animate(
    [{ opacity: 0, transform: 'translateY(6px)', filter: 'blur(2px)' }, { opacity: 1, transform: 'none', filter: 'blur(0)' }],
    { duration: 220, delay: retraso, easing: SALIDA, fill: 'backwards' },
  );
}

/* ---------- Avisos ---------- */
export function avisar(texto: string) {
  let zona = document.querySelector<HTMLElement>('.avisos');
  if (!zona) {
    zona = document.createElement('div');
    zona.className = 'avisos';
    zona.setAttribute('role', 'status');
    document.body.append(zona);
  }
  while (zona.childElementCount > 2) zona.firstElementChild!.remove();
  const aviso = document.createElement('p');
  aviso.className = 'aviso';
  aviso.textContent = texto;
  zona.append(aviso);
  let resta = 3800, inicio = Date.now(), reloj = 0;
  const cerrar = () => { aviso.classList.add('sale'); setTimeout(() => aviso.remove(), 200); };
  const seguir = () => { clearTimeout(reloj); inicio = Date.now(); reloj = window.setTimeout(cerrar, resta); };
  const pausar = () => { clearTimeout(reloj); resta -= Date.now() - inicio; };
  aviso.onpointerenter = pausar;
  aviso.onpointerleave = seguir;
  seguir();
}

/* ---------- Controles segmentados ----------
   Una copia ya pintada como activa se recorta sobre la opción elegida: el color cambia justo donde pasa el borde. */
function segmentado(grupo: HTMLElement) {
  const opciones = Array.from(grupo.querySelectorAll<HTMLElement>('.seg-item'));
  if (!opciones.length) return;
  const capa = document.createElement('div');
  capa.className = 'seg-capa';
  capa.setAttribute('aria-hidden', 'true');
  opciones.forEach(o => {
    const copia = document.createElement('span');
    copia.className = 'seg-item';
    copia.innerHTML = o.innerHTML;
    capa.append(copia);
  });
  grupo.append(capa);
  const activa = () => opciones.find(o => o.getAttribute('aria-pressed') === 'true' || o.getAttribute('aria-current') === 'true');
  const mover = () => {
    const o = activa();
    if (!o || !grupo.offsetWidth) { capa.style.clipPath = 'inset(0 100% 0 0 round 980px)'; return; }
    const w = capa.offsetWidth, h = capa.offsetHeight;
    const x = o.offsetLeft - capa.offsetLeft, y = o.offsetTop - capa.offsetTop;
    capa.style.clipPath = `inset(${y}px ${w - x - o.offsetWidth}px ${h - y - o.offsetHeight}px ${x}px round 980px)`;
  };
  mover();
  grupo.classList.add('seg-listo');
  requestAnimationFrame(() => requestAnimationFrame(() => capa.classList.add('seg-mueve')));
  new MutationObserver(mover).observe(grupo, { attributes: true, subtree: true, attributeFilter: ['aria-pressed', 'aria-current'] });
  new ResizeObserver(() => { capa.classList.remove('seg-mueve'); mover(); requestAnimationFrame(() => capa.classList.add('seg-mueve')); }).observe(grupo);
  void document.fonts?.ready.then(mover);
}

/* ---------- Ventanas: en el celular son hojas que se arrastran hacia abajo ---------- */
function hoja(dialogo: HTMLDialogElement) {
  const asa = document.createElement('div');
  asa.className = 'asa';
  asa.setAttribute('aria-hidden', 'true');
  dialogo.prepend(asa);
  dialogo.addEventListener('click', e => { if (e.target !== dialogo) return;
    const c = dialogo.getBoundingClientRect();
    if (e.clientX < c.left || e.clientX > c.right || e.clientY < c.top || e.clientY > c.bottom) dialogo.close();
  });
  let y0 = 0, dedo = -1;
  let rastro: [number, number][] = []; // últimas posiciones: la velocidad se mide al soltar, no en todo el gesto
  asa.addEventListener('pointerdown', e => {
    if (dedo !== -1) return;
    dedo = e.pointerId; y0 = e.clientY; rastro = [[performance.now(), e.clientY]];
    asa.setPointerCapture(dedo);
    dialogo.classList.add('arrastra');
  });
  asa.addEventListener('pointermove', e => {
    if (e.pointerId !== dedo) return;
    const d = e.clientY - y0;
    rastro = [...rastro.slice(-5), [performance.now(), e.clientY]];
    dialogo.style.transform = `translateY(${d > 0 ? d : -Math.sqrt(-d) * 1.5}px)`;
  });
  const soltar = (e: PointerEvent) => {
    if (e.pointerId !== dedo) return;
    dedo = -1;
    const ahora = performance.now(), cerca = rastro.find(r => ahora - r[0] < 100);
    const d = e.clientY - y0, v = cerca ? (e.clientY - cerca[1]) / Math.max(1, ahora - cerca[0]) : 0;
    dialogo.classList.remove('arrastra');
    dialogo.style.transform = '';
    if (e.type === 'pointerup' && (d > dialogo.offsetHeight * .35 || (d > 12 && v > .11))) dialogo.close();
  };
  asa.addEventListener('pointerup', soltar);
  asa.addEventListener('pointercancel', soltar);
}

/* ---------- Videos: portada limpia con un botón claro ---------- */
const TRIANGULO = '<svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path d="M5.5 3.2v13.6a.6.6 0 0 0 .92.5l10.6-6.8a.6.6 0 0 0 0-1L6.42 2.7a.6.6 0 0 0-.92.5Z"/></svg>';
const PAUSA = '<svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><rect x="4.5" y="3" width="4" height="14" rx="1.2"/><rect x="11.5" y="3" width="4" height="14" rx="1.2"/></svg>';
function reproductor(video: HTMLVideoElement) {
  const marco = document.createElement('div');
  marco.className = 'marco-video';
  video.before(marco);
  marco.append(video);
  const ambiente = video.id === 'hero-video';
  const boton = document.createElement('button');
  boton.type = 'button';
  boton.className = 'reproducir' + (ambiente ? ' esquina' : '');
  const nombre = video.getAttribute('aria-label') || 'video';
  const pintar = () => {
    const corre = !video.paused;
    boton.innerHTML = `<span class="icono" data-ver="${!corre}">${TRIANGULO}</span><span class="icono" data-ver="${corre}">${PAUSA}</span>`;
    boton.setAttribute('aria-label', (corre ? 'Pausar: ' : 'Reproducir: ') + nombre);
  };
  pintar();
  video.controls = false;
  marco.append(boton);
  boton.onclick = () => { if (video.paused) void video.play().catch(() => { video.controls = true; }); else video.pause(); };
  video.addEventListener('play', () => { if (ambiente) return pintar(); marco.classList.add('corre'); video.controls = true; });
  video.addEventListener('pause', () => { if (ambiente) pintar(); });
  video.addEventListener('ended', () => { if (!ambiente) { marco.classList.remove('corre'); video.controls = false; video.load(); } });
}

/* ---------- Entrada de bloques al bajar, una sola vez ---------- */
function entradas() {
  if (sinMovimiento() || !('IntersectionObserver' in window)) return;
  const lista = Array.from(document.querySelectorAll<HTMLElement>(
    'main>section>h2,main .story-heading,main .story-row,main .archivo>*,main .casos article,main .map-layout>*,main .atlas-grid>*,main .rain-feature>*,main .rain-lab>*,main .canton-scenes figure,main .civic-sources>*,main .section-intro,main .bancos-layout>*,main .experience-list article,main .mindo-grid>*,main .mindo-facts>div,main .food-row,main .timeline>div,main .gallery-heading,main .local-archive',
  )).filter(el => el.getBoundingClientRect().top > innerHeight * .95);
  lista.forEach(el => el.classList.add('espera'));
  const ojo = new IntersectionObserver(vistas => {
    vistas.filter(v => v.isIntersecting).forEach((v, i) => {
      const el = v.target as HTMLElement;
      ojo.unobserve(el);
      el.style.transitionDelay = Math.min(i, 5) * 50 + 'ms';
      el.classList.add('entra');
      el.classList.remove('espera');
      setTimeout(() => { el.classList.remove('entra'); el.style.transitionDelay = ''; }, 900);
    });
  }, { rootMargin: '0px 0px -6% 0px' });
  lista.forEach(el => ojo.observe(el));
}

/* ---------- Barra de secciones ---------- */
function secciones() {
  const barra = document.querySelector<HTMLElement>('.site-navigation');
  if (!barra) return;
  const fijar = () => barra.classList.toggle('fija', scrollY > 60);
  addEventListener('scroll', fijar, { passive: true });
  fijar();
  const enlaces = Array.from(document.querySelectorAll<HTMLAnchorElement>('#site-links .seg-item[href*="#"]'));
  const pares = enlaces.map(a => [a, document.getElementById(a.hash.slice(1))] as const).filter(p => p[1]);
  if (!pares.length) return;
  const marcar = () => {
    let actual: HTMLAnchorElement | undefined;
    let tope = -Infinity;
    for (const [a, s] of pares) {
      const y = s!.getBoundingClientRect().top;
      if (y < innerHeight * .4 && y > tope) { tope = y; actual = a; }
    }
    enlaces.forEach(a => { const v = a === actual ? 'true' : null; if (a.getAttribute('aria-current') !== v) v ? a.setAttribute('aria-current', v) : a.removeAttribute('aria-current'); });
  };
  let cuadro = 0;
  addEventListener('scroll', () => { if (!cuadro) cuadro = requestAnimationFrame(() => { cuadro = 0; marcar(); }); }, { passive: true });
  marcar();
}

/* ---------- Claro y oscuro ---------- */
function tema() {
  const boton = document.querySelector<HTMLButtonElement>('#theme');
  const so = matchMedia('(prefers-color-scheme: dark)');
  let guardado = 'auto';
  try { guardado = localStorage.smbTheme || 'auto'; } catch {}
  const oscuro = () => guardado === 'dark' || (guardado === 'auto' && so.matches);
  const aplicar = () => {
    document.documentElement.toggleAttribute('data-dark', oscuro());
    boton?.setAttribute('aria-label', oscuro() ? 'Usar modo claro' : 'Usar modo oscuro');
  };
  aplicar();
  so.onchange = aplicar;
  if (boton) boton.onclick = () => {
    guardado = oscuro() ? 'light' : 'dark';
    try { localStorage.smbTheme = guardado; } catch {}
    if (document.startViewTransition && !sinMovimiento()) document.startViewTransition(aplicar);
    else aplicar();
  };
}

/* ---------- Deslizadores: el tramo recorrido se pinta ---------- */
export const pintarRango = (r: HTMLInputElement) =>
  r.style.setProperty('--v', String((Number(r.value) - Number(r.min || 0)) / (Number(r.max || 100) - Number(r.min || 0))));

tema();
secciones();
document.querySelectorAll<HTMLElement>('.seg').forEach(segmentado);
document.querySelectorAll<HTMLDialogElement>('dialog').forEach(hoja);
document.querySelectorAll<HTMLVideoElement>('video[controls]').forEach(reproductor);
document.querySelectorAll<HTMLInputElement>('input[type=range]').forEach(pintarRango);
document.addEventListener('input', e => { const r = e.target as HTMLInputElement; if (r.type === 'range') pintarRango(r); });
document.addEventListener('click', e => {
  const a = (e.target as Element).closest<HTMLElement>('a[data-place]');
  if (a) avisar('Ubicación elegida: ' + a.dataset.place);
});
entradas();
