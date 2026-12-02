{
  const top = document.querySelector('header.top');
  const menuBtn = document.querySelector('.menu-btn');
  if (menuBtn) menuBtn.addEventListener('click', () => {
    const open = top.classList.toggle('open');
    menuBtn.setAttribute('aria-expanded', open);
  });

  const track = document.querySelector('.slides');
  if (track) {
    const slides = [...track.children];
    const dots = document.querySelector('.dots');
    dots.innerHTML = slides.map((s, i) => `<button type="button" aria-label="第 ${i + 1} 張：${s.dataset.name}">${s.dataset.name}</button>`).join('');
    const dotBtns = [...dots.children];
    let cur = 0;
    const go = i => { cur = (i + slides.length) % slides.length; track.scrollTo({ left: slides[cur].offsetLeft, behavior: 'smooth' }); };
    dotBtns.forEach((b, i) => b.addEventListener('click', () => go(i)));
    document.querySelector('.prev').addEventListener('click', () => go(cur - 1));
    document.querySelector('.next').addEventListener('click', () => go(cur + 1));
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { cur = slides.indexOf(e.target); dotBtns.forEach((b, i) => b.setAttribute('aria-current', i === cur)); }
    }), { root: track, threshold: .6 });
    slides.forEach(s => io.observe(s));
    track.addEventListener('keydown', e => { if (e.key === 'ArrowRight') go(cur + 1); if (e.key === 'ArrowLeft') go(cur - 1); });

    // 自動播放：每 6 秒換一張；滑鼠移入、鍵盤聚焦、分頁切走時暫停；系統設定「減少動態」時不自動播放
    const hero = document.querySelector('.hero');
    const pauseBtn = document.querySelector('.hero-ctl .pause');
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let userPaused = reduce, hover = false, timer = null;
    const tick = () => { if (!userPaused && !hover && !document.hidden) go(cur + 1); };
    const start = () => { clearInterval(timer); timer = setInterval(tick, 6000); };
    const setPaused = p => { userPaused = p; pauseBtn.textContent = p ? '▶' : '❚❚'; pauseBtn.setAttribute('aria-label', p ? '播放輪播' : '暫停輪播'); };
    setPaused(userPaused);
    pauseBtn.addEventListener('click', () => { setPaused(!userPaused); start(); });
    hero.addEventListener('mouseenter', () => { hover = true; });
    hero.addEventListener('mouseleave', () => { hover = false; });
    hero.addEventListener('focusin', () => { hover = true; });
    hero.addEventListener('focusout', () => { hover = false; });
    [...dotBtns, document.querySelector('.prev'), document.querySelector('.next')].forEach(b => b.addEventListener('click', start));
    start();
  }

  const fab = document.querySelector('.chat-fab');
  const box = document.querySelector('.chat-box');
  if (fab) fab.addEventListener('click', () => { const s = box.classList.toggle('show'); fab.setAttribute('aria-expanded', s); });

  // 流程軌道：捲到畫面時依序點亮，之後光點沿軌道循環
  const trackEl = document.getElementById('track');
  if (trackEl) {
    const steps = [...trackEl.querySelectorAll('.step')];
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    new IntersectionObserver((es, o) => es.forEach(e => {
      if (!e.isIntersecting) return;
      o.disconnect();
      trackEl.style.setProperty('--p', 1);
      steps.forEach((s, i) => setTimeout(() => s.classList.add('lit'), still ? 0 : i * 400));
      if (still) return;
      setTimeout(() => {
        trackEl.classList.add('loop');
        let n = 0;
        const tick = () => { steps.forEach((x, j) => x.classList.toggle('now', j === n)); n = (n + 1) % steps.length; };
        tick(); setInterval(tick, 1600);
      }, 1800);
    }), { threshold: .35 }).observe(trackEl);
  }

  const filter = document.querySelector('.filter');
  if (filter) {
    const posts = [...document.querySelectorAll('#articles .post')];
    filter.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      filter.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
      const k = b.dataset.k;
      posts.forEach(p => { p.hidden = k !== 'all' && !p.dataset.k.split(' ').includes(k); });
    });
  }

  const form = document.querySelector('form.contact');
  if (form) form.addEventListener('submit', e => {
    e.preventDefault();
    let ok = true;
    form.querySelectorAll('[required]').forEach(f => {
      const err = f.parentElement.querySelector('.err');
      const bad = !f.value.trim() || (f.type === 'email' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.value));
      if (err) err.textContent = bad ? (f.type === 'email' ? '請輸入正確的公司信箱' : '此欄必填') : '';
      if (bad) ok = false;
    });
    if (!ok) return;
    form.innerHTML = '<p class="ok">試作版不會真的送出。正式上線時，這裡會接 Webflow 表單，並顯示「已收到您的詢問，將於一個工作天內回覆」。</p>';
  });
  if (form) form.addEventListener('input', e => { const err = e.target.parentElement.querySelector('.err'); if (err) err.textContent = ''; });
}
