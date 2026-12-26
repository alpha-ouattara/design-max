/* Design Max — motion kit. Zéro dépendance. Le contenu reste lisible sans ce script. */
window.DMotion = (() => {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const fine = window.matchMedia('(hover: hover) and (pointer: fine)');
  const still = () => reduce.matches;
  const token = (name, fallback) =>
    getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback;
  const ms = (name, fallback) => parseFloat(token(name, '')) || fallback;
  const spring = (kind = 'soft') => ({
    duration: ms(`--mk-dur-${kind}`, 450),
    easing: token(`--mk-spring-${kind}`, 'cubic-bezier(0.16, 1, 0.3, 1)'),
  });
  let run = 0;

  let veiled = false;
  /** Voile : un aplat couvre l'écran, la vue change dessous, puis il se retire. Tous navigateurs. */
  async function veil(update) {
    if (still() || veiled || !document.body.animate) { update(); return; }
    veiled = true;
    const panel = document.createElement('div');
    panel.className = 'mk-veil';
    panel.setAttribute('aria-hidden', 'true');
    document.body.append(panel);
    const timing = { duration: ms('--mk-exit', 260) + 120, easing: token('--mk-emph', 'ease-in-out'), fill: 'forwards' };
    let swapped = false;
    try {
      await panel.animate([{ clipPath: 'polygon(0 100%,100% 115%,100% 115%,0 100%)' },
        { clipPath: 'polygon(0 -15%,100% 0,100% 115%,0 100%)' }], timing).finished;
      swapped = true;
      update();
      await panel.animate([{ clipPath: 'polygon(0 -15%,100% 0,100% 115%,0 100%)' },
        { clipPath: 'polygon(0 -15%,100% 0,100% 0,0 -15%)' }], timing).finished;
    } catch (error) {
      if (!swapped) update(); // ne jamais perdre le changement de vue
      else throw error;
    } finally {
      panel.remove();
      veiled = false;
    }
  }

  /** Transition de vue : veil, depth, curtain, iris, slats, forward, back, morph. */
  function transition(update, { type = 'depth', event } = {}) {
    const root = document.documentElement;
    if (type === 'veil') return veil(update);
    if (!document.startViewTransition || still()) {
      update();
      return Promise.resolve();
    }
    if (event) {
      // Au clavier, clientX/Y valent 0 : partir du centre de l'élément.
      const box = event.currentTarget?.getBoundingClientRect?.();
      const x = event.clientX || (box ? box.left + box.width / 2 : innerWidth / 2);
      const y = event.clientY || (box ? box.top + box.height / 2 : innerHeight / 2);
      root.style.setProperty('--mk-x', `${x}px`);
      root.style.setProperty('--mk-y', `${y}px`);
    }
    const id = ++run;
    root.dataset.vt = type;
    const vt = document.startViewTransition(update);
    vt.ready.catch(() => {}); // transition interrompue par la suivante
    return vt.finished.finally(() => {
      if (id === run) delete root.dataset.vt;
    });
  }

  /** Élément partagé : `from` devient l'élément renvoyé par update(). */
  function morph(from, update, name = 'mk-shared') {
    if (from) from.style.viewTransitionName = name;
    let to;
    return transition(() => {
      if (from) from.style.viewTransitionName = '';
      to = update();
      if (to) to.style.viewTransitionName = name;
    }, { type: 'morph' }).finally(() => {
      if (to) to.style.viewTransitionName = '';
    });
  }

  /** FLIP : réordonner, filtrer ou ajouter sans téléportation. Les éléments portent data-key. */
  function flip(container, update) {
    const items = () => [...container.querySelectorAll('[data-key]')];
    const before = new Map(items().map((el) => [el.dataset.key, el.getBoundingClientRect()]));
    update();
    if (still()) return;
    const { duration, easing } = spring('soft');
    items().forEach((el) => {
      el.getAnimations().forEach((a) => a.cancel());
      const now = el.getBoundingClientRect();
      const old = before.get(el.dataset.key);
      if (!old) {
        el.animate([{ opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1 }], { duration, easing });
      } else if (old.left !== now.left || old.top !== now.top) {
        el.animate([{ translate: `${old.left - now.left}px ${old.top - now.top}px` }, { translate: '0 0' }],
          { duration, easing });
      }
    });
  }

  /** Découpe un titre en mots ou lettres et les fait surgir. Texte intact pour les lecteurs d'écran. */
  function split(el, { by = 'words', step = by === 'chars' ? 22 : 55, max = 700 } = {}) {
    if (still() || el.dataset.mkSplit) return;
    if (el.children.length) return; // ne pas détruire un balisage interne
    el.dataset.mkSplit = '1';
    const text = el.textContent.trim().replace(/\s+/g, ' ');
    const make = (tag, cls, content) => {
      const node = document.createElement(tag);
      node.className = cls;
      if (content) node.textContent = content;
      return node;
    };
    const visual = make('span', '');
    visual.setAttribute('aria-hidden', 'true');
    const units = [];
    text.split(' ').forEach((word, i) => {
      const box = make('span', 'mk-word');
      const parts = by === 'chars' ? [...new Intl.Segmenter().segment(word)].map((s) => s.segment) : [word];
      parts.forEach((part) => {
        const unit = make('span', 'mk-unit', part);
        units.push(unit);
        box.append(unit);
      });
      if (i) visual.append(' ');
      visual.append(box);
    });
    el.replaceChildren(make('span', 'mk-sr', text), visual);
    const gap = Math.min(step, max / Math.max(units.length - 1, 1));
    units.forEach((unit, i) => unit.animate(
      [{ transform: 'translateY(115%) rotate(4deg)' }, { transform: 'none' }],
      { duration: ms('--mk-hero', 750), delay: i * gap, easing: token('--mk-out', 'ease-out'), fill: 'backwards' },
    ));
  }

  /** Compteur : la valeur finale est déjà dans le HTML (data-mk-count="1284"). */
  function count(el, signal) {
    const end = Number(el.dataset.mkCount);
    if (still() || !Number.isFinite(end)) return;
    const digits = (el.dataset.mkCount.split('.')[1] || '').length;
    const format = new Intl.NumberFormat(document.documentElement.lang || undefined,
      { minimumFractionDigits: digits, maximumFractionDigits: digits });
    const final = el.textContent;
    const start = performance.now();
    const tick = (now) => {
      if (signal?.aborted) { el.textContent = final; return; }
      const p = Math.min((now - start) / 1200, 1);
      el.textContent = p < 1 ? format.format(end * (1 - (1 - p) ** 4)) : final;
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  /** Ressort interruptible pour le geste : conserve la vitesse quand la cible change. */
  function follow(onUpdate, { stiffness = 220, damping = 22 } = {}) {
    let x = 0, v = 0, target = 0, frame = 0, last = 0;
    const tick = (now) => {
      let dt = Math.min((now - last) / 1000, 1 / 20);
      last = now;
      while (dt > 0) { // sous-pas fixes : stable à 30 comme à 120 Hz
        const h = Math.min(dt, 1 / 240);
        v += (stiffness * (target - x) - damping * v) * h;
        x += v * h;
        dt -= h;
      }
      const done = Math.abs(target - x) < 0.3 && Math.abs(v) < 5;
      if (done) { x = target; v = 0; }
      onUpdate(x);
      frame = done ? 0 : requestAnimationFrame(tick);
    };
    return {
      set(next) {
        target = next;
        if (still()) { x = next; v = 0; onUpdate(x); return; }
        if (!frame) { last = performance.now(); frame = requestAnimationFrame(tick); }
      },
      jump(next, velocity = 0) { // pendant le geste : suivre le doigt sans ressort
        cancelAnimationFrame(frame); frame = 0;
        x = target = next; v = velocity; onUpdate(x);
      },
      stop() { cancelAnimationFrame(frame); frame = 0; },
    };
  }

  /** Active les attributs data-mk-* sous `scope`. Renvoie une fonction de nettoyage. */
  function mount(scope = document) {
    const abort = new AbortController();
    const { signal } = abort;
    const all = (selector) => [...scope.querySelectorAll(selector)];

    all('[data-mk-split]').forEach((el) => split(el, { by: el.dataset.mkSplit || 'words' }));

    // Révélations, compteurs et tracés : une seule fois, à l'entrée dans l'écran
    const seen = new IntersectionObserver((entries) => {
      entries.filter((e) => e.isIntersecting).forEach(({ target: el }, i) => {
        seen.unobserve(el);
        if (el.matches('[data-mk-reveal]')) {
          el.classList.remove('mk-wait');
          el.animate([{ opacity: 0, translate: '0 32px' }, { opacity: 1, translate: '0 0' }],
            { ...spring('soft'), delay: Math.min(i, 5) * 60, fill: 'backwards' });
        }
        if (el.matches('[data-mk-count]')) count(el, signal);
        if (el.matches('.mk-draw')) el.classList.add('mk-go');
      });
    }, { threshold: 0 }); // 0 : un bloc très haut doit aussi se révéler
    if (!still()) {
      all('[data-mk-reveal]').forEach((el) => el.classList.add('mk-wait'));
      all('[data-mk-reveal], [data-mk-count], .mk-draw').forEach((el) => seen.observe(el));
    }

    // Récit au défilement : --mk-progress va de 0 à 1 pendant que la section défile
    const scenes = all('[data-mk-scroll]');
    let queued = 0;
    const measure = () => {
      queued = 0;
      scenes.forEach((el) => {
        const box = el.getBoundingClientRect();
        const travel = box.height - innerHeight;
        const p = travel > 0 ? -box.top / travel : (innerHeight - box.top) / (innerHeight + box.height);
        el.style.setProperty('--mk-progress', still() ? 1 : Math.min(Math.max(p, 0), 1).toFixed(4));
      });
    };
    const request = () => { queued ||= requestAnimationFrame(measure); };
    if (scenes.length) {
      addEventListener('scroll', request, { passive: true, signal });
      addEventListener('resize', request, { signal });
      reduce.addEventListener('change', request, { signal });
      measure();
    }

    // Pointeur précis uniquement : aimant, inclinaison, halo
    all('.mk-magnetic, .mk-tilt, .mk-spot').forEach((el) => {
      el.addEventListener('pointermove', (e) => {
        if (!fine.matches || still()) return;
        const box = el.getBoundingClientRect();
        const px = (e.clientX - box.left) / box.width - 0.5;
        const py = (e.clientY - box.top) / box.height - 0.5;
        el.style.setProperty('--mk-mx', `${(px + 0.5) * 100}%`);
        el.style.setProperty('--mk-my', `${(py + 0.5) * 100}%`);
        el.style.setProperty('--mk-dx', `${px * 12}px`);
        el.style.setProperty('--mk-dy', `${py * 10}px`);
        el.style.setProperty('--mk-rx', `${-py * 8}deg`);
        el.style.setProperty('--mk-ry', `${px * 8}deg`);
      }, { signal });
      el.addEventListener('pointerleave', () => {
        ['--mk-dx', '--mk-dy', '--mk-rx', '--mk-ry'].forEach((p) => el.style.removeProperty(p));
      }, { signal });
    });

    return () => {
      abort.abort();
      seen.disconnect();
      cancelAnimationFrame(queued);
      all('.mk-wait').forEach((el) => el.classList.remove('mk-wait'));
    };
  }

  return { transition, morph, flip, split, count, follow, mount, spring, reduced: still };
})();
