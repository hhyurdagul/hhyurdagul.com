// Players for looping figures, inlined by `fig(…, replay=true)`.

// Runs start() while the figure is on screen and not paused, stop() otherwise.
// Returns whether it plays by itself: never under reduced motion, so a figure
// must already show its finished state.
function player(root, start, stop) {
  const toggle = root.querySelector('.replay-toggle');
  const autoplay = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  let playing = autoplay, visible = false;
  const sync = () => {
    stop();
    toggle.textContent = playing ? 'Pause' : 'Play';
    if (playing && visible) start();
  };
  sync();
  toggle.hidden = false;
  toggle.addEventListener('click', () => { playing = !playing; sync(); });
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; sync(); }, { threshold: 0.3 }).observe(root);
  return autoplay;
}

// Calls draw(ms) every frame, wrapping at `length`.
function replay(root, length, draw) {
  let frame = 0, last = 0, t = 0;
  const step = (now) => {
    // Clamped, so a stalled tab resumes where it stopped.
    t = (t + Math.min(Math.max(now - last, 0), 100)) % length;
    last = now;
    draw(t);
    frame = requestAnimationFrame(step);
  };
  const start = () => {
    last = performance.now();
    frame = requestAnimationFrame(step);
  };
  if (player(root, start, () => cancelAnimationFrame(frame))) draw(0);
}

// A chart line read from its static polyline, and drawn only up to point `i`,
// which may fall between two points; nothing for a negative `i`. Returns what is shown.
replay.line = (node) => ({ node, pts: node.getAttribute('points').split(' ').map((p) => p.split(',').map(Number)) });
replay.trace = ({ node, pts }, i) => {
  let shown = [];
  if (i >= 0) {
    const k = Math.min(Math.floor(i), pts.length - 2), f = i - k;
    const [a, b] = [pts[k], pts[k + 1]];
    shown = [...pts.slice(0, k + 1), [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]];
  }
  node.setAttribute('points', shown.join(' '));
  return shown;
};
