// Hero slider: moves on to the right every 1.5 s, endless. Stands still on pause, hover, focus, touch,
// in a hidden tab, out of view and with prefers-reduced-motion.
(() => {
  const root = document.querySelector('.slides');
  if (!root || !root.animate) return;
  const box = root.querySelector('.slide-box'), keys = root.querySelector('.slide-keys');
  let slides = [...box.children];
  const holdKey = keys.querySelector('.hold');
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const STEP = 1500, GLIDE = 600;
  const holds = new Set();
  let at = 0, busy = false, timer, back, ready = false, paused = false;

  const running = () => ready && !paused && !still.matches && !holds.size && !document.hidden;
  function plan() {
    clearTimeout(timer);
    box.setAttribute('aria-live', paused || still.matches ? 'polite' : 'off');
    if (running()) timer = setTimeout(() => go(1), STEP);
  }
  function hold(why, on) {
    on ? holds.add(why) : holds.delete(why);
    plan();
  }
  // way 1: everything glides to the right and the next picture comes in from the left; way -1: the other way round
  function go(way) {
    if (busy || !ready) return;
    const from = slides[at], to = slides[at = (at + way + slides.length) % slides.length];
    const time = {duration: still.matches ? 0 : GLIDE, easing: 'cubic-bezier(.6,0,.2,1)'};
    busy = true;
    to.classList.add('on');
    from.setAttribute('aria-hidden', 'true');
    to.removeAttribute('aria-hidden');
    to.animate({transform: [`translateX(${-100 * way}%)`, 'translateX(0)']}, time);
    from.animate({transform: ['translateX(0)', `translateX(${100 * way}%)`]}, time).onfinish = () => {
      from.classList.remove('on');
      busy = false;
    };
    plan();
  }

  keys.querySelector('.next').addEventListener('click', () => go(1));
  keys.querySelector('.prev').addEventListener('click', () => go(-1));
  holdKey.addEventListener('click', () => {
    paused = !paused;
    if (!paused) holds.clear();
    root.classList.toggle('paused', paused);
    holdKey.setAttribute('aria-label', paused ? root.dataset.play : root.dataset.pause);
    plan();
  });
  root.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight') go(1);
    else if (e.key === 'ArrowLeft') go(-1);
    else return;
    e.preventDefault();
  });
  root.addEventListener('pointerenter', e => e.pointerType === 'mouse' && hold('hover', true));
  root.addEventListener('pointerleave', e => e.pointerType === 'mouse' && hold('hover', false));
  root.addEventListener('focusin', e => e.target.matches(':focus-visible') && hold('focus', true));
  root.addEventListener('focusout', () => hold('focus', false));

  let x0 = null, y0;
  box.addEventListener('touchstart', e => {
    x0 = e.touches[0].clientX;
    y0 = e.touches[0].clientY;
    clearTimeout(back);
    hold('touch', true);
  }, {passive: true});
  const lift = e => {
    const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
    if (e.type === 'touchend' && Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) go(dx > 0 ? 1 : -1);
    back = setTimeout(() => hold('touch', false), 2500);
  };
  box.addEventListener('touchend', lift);
  box.addEventListener('touchcancel', lift);

  document.addEventListener('visibilitychange', plan);
  still.addEventListener('change', () => { root.classList.toggle('still', still.matches); plan(); });
  new IntersectionObserver(([e]) => hold('away', !e.isIntersecting)).observe(root);

  // the other pictures load only after the page; the movement starts when they are ready to be shown
  function start() {
    root.classList.toggle('still', still.matches);
    slides.forEach((s, i) => {
      if (!i) return;
      s.setAttribute('aria-hidden', 'true');
      s.hidden = false;
      s.querySelector('img').loading = 'eager';
    });
    // a picture that does not arrive is left out; with fewer than two the first one simply stays
    Promise.all(slides.map(s => s.querySelector('img').decode().then(() => s, () => null))).then(got => {
      slides = got.filter(Boolean);
      if (slides.length < 2 || !got[0]) return;
      ready = true;
      keys.hidden = false;
      plan();
    });
  }
  document.readyState === 'complete' ? start() : addEventListener('load', start);
})();

// Show case: two buttons move it by one insect. Everything else (swipe, wheel, arrow keys) is the browser's own scrolling.
(() => {
  for (const show of document.querySelectorAll('.show')) {
    const rail = show.querySelector('.rail'), keys = show.querySelector('.show-keys');
    const step = way => rail.scrollBy({left: way * (rail.children[1].offsetLeft - rail.children[0].offsetLeft),
      behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
    keys.querySelector('.prev').addEventListener('click', () => step(-1));
    keys.querySelector('.next').addEventListener('click', () => step(1));
    keys.hidden = false;
  }
})();
