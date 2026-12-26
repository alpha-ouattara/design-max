/* Design Max — motion kit (View Transitions avec repli immédiat) */
window.DMotion = (() => {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  let run = 0;

  function transition(update, { type = 'depth', event } = {}) {
    const root = document.documentElement;
    if (!document.startViewTransition || reduce.matches) {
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

  return { transition };
})();
