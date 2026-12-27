const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const mouse = matchMedia('(hover: hover)').matches;

const header = document.querySelector('.header');
let lastY = scrollY;
addEventListener('scroll', () => {
  header.classList.toggle('scrolled', scrollY > 10);
  header.classList.toggle('hidden', scrollY > lastY && scrollY > 200);
  lastY = scrollY;
}, { passive: true });

function countUp(el) {
  const total = Number(el.textContent);
  if (!total) return;
  const start = performance.now();
  function step(now) {
    const part = Math.min((now - start) / 1200, 1);
    el.textContent = Math.round(total * (1 - (1 - part) ** 3));
    if (part < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

if (!calm) {
  const observer = new IntersectionObserver((entries) => {
    entries.filter((entry) => entry.isIntersecting).forEach((entry, i) => {
      const el = entry.target;
      observer.unobserve(el);
      el.style.setProperty('--delay', `${Math.min(i, 8) * 0.08}s`);
      el.classList.add('show');
      el.querySelectorAll('.number').forEach(countUp);
      el.addEventListener('animationend', (event) => {
        if (event.target === el) el.classList.remove('reveal', 'show');
      });
    });
  });
  document.querySelectorAll('.card, .row, .page h2').forEach((el) => {
    el.classList.add('reveal');
    observer.observe(el);
  });

  const title = document.querySelector('.hero h1');
  if (title) {
    const words = title.textContent.split(' ');
    title.textContent = '';
    words.forEach((word, i) => {
      const span = document.createElement('span');
      span.className = 'word';
      span.textContent = word;
      span.style.animationDelay = `${i * 0.14}s`;
      title.append(span, ' ');
    });
  }
}

if (!calm && mouse) {
  document.querySelectorAll('.tile').forEach((tile) => {
    tile.addEventListener('pointermove', (event) => {
      const box = tile.getBoundingClientRect();
      const x = (event.clientX - box.left) / box.width - 0.5;
      const y = (event.clientY - box.top) / box.height - 0.5;
      tile.style.setProperty('--ry', `${x * 9}deg`);
      tile.style.setProperty('--rx', `${y * -9}deg`);
    });
    tile.addEventListener('pointerleave', () => {
      tile.style.removeProperty('--rx');
      tile.style.removeProperty('--ry');
    });
  });

  const hero = document.querySelector('.hero');
  if (hero) {
    hero.addEventListener('pointermove', (event) => {
      const x = event.clientX / innerWidth - 0.5;
      const y = event.clientY / innerHeight - 0.5;
      hero.querySelectorAll('.stack a').forEach((el, i) => {
        el.style.setProperty('--mx', `${x * (i + 1) * 18}px`);
        el.style.setProperty('--my', `${y * (i + 1) * 18}px`);
      });
    });
  }
}

document.addEventListener('pointerdown', (event) => {
  const button = event.target.closest('button, .btn');
  if (!button || calm) return;
  const box = button.getBoundingClientRect();
  const size = box.width * 2;
  const wave = document.createElement('span');
  wave.className = 'ripple';
  wave.style.width = wave.style.height = `${size}px`;
  wave.style.left = `${event.clientX - box.left - size / 2}px`;
  wave.style.top = `${event.clientY - box.top - size / 2}px`;
  wave.addEventListener('animationend', () => wave.remove());
  button.append(wave);
});

if (!calm) {
  const sky = document.createElement('canvas');
  sky.className = 'sky';
  document.body.append(sky);
  const draw = sky.getContext('2d');
  const colors = ['#ffffff', '#9db2ff', '#ffb38a', '#7fe3f2'];
  const cursor = { x: -999, y: -999 };
  let dots = [];

  function resize() {
    sky.width = innerWidth;
    sky.height = innerHeight;
    const count = Math.min(90, Math.round(innerWidth * innerHeight / 14000));
    dots = Array.from({ length: count }, () => ({
      x: Math.random() * sky.width,
      y: Math.random() * sky.height,
      dx: (Math.random() - 0.5) * 0.6,
      dy: (Math.random() - 0.5) * 0.6,
      size: Math.random() * 2 + 1.2,
      color: colors[Math.floor(Math.random() * colors.length)],
    }));
  }

  function line(a, b, reach) {
    const far = Math.hypot(a.x - b.x, a.y - b.y);
    if (far > reach) return;
    draw.globalAlpha = (1 - far / reach) * 0.55;
    draw.beginPath();
    draw.moveTo(a.x, a.y);
    draw.lineTo(b.x, b.y);
    draw.stroke();
  }

  function frame() {
    draw.clearRect(0, 0, sky.width, sky.height);
    draw.strokeStyle = '#b4c2ff';
    dots.forEach((dot, i) => {
      dot.x = (dot.x + dot.dx + sky.width) % sky.width;
      dot.y = (dot.y + dot.dy + sky.height) % sky.height;
      for (let k = i + 1; k < dots.length; k++) line(dot, dots[k], 130);
      line(dot, cursor, 210);
      if (Math.hypot(dot.x - cursor.x, dot.y - cursor.y) < 210) {
        dot.x += (cursor.x - dot.x) * 0.006;
        dot.y += (cursor.y - dot.y) * 0.006;
      }
      draw.globalAlpha = 0.9;
      draw.fillStyle = dot.color;
      draw.beginPath();
      draw.arc(dot.x, dot.y, dot.size, 0, Math.PI * 2);
      draw.fill();
    });
    requestAnimationFrame(frame);
  }

  addEventListener('pointermove', (event) => {
    cursor.x = event.clientX;
    cursor.y = event.clientY;
  });
  document.addEventListener('pointerleave', () => {
    cursor.x = cursor.y = -999;
  });
  let width = innerWidth;
  addEventListener('resize', () => {
    if (innerWidth !== width) resize();
    width = innerWidth;
  });
  resize();
  frame();
}
