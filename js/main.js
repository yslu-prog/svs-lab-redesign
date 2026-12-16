const EN = (document.documentElement.lang || '').startsWith('en');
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
    dots.innerHTML = slides.map((s, i) => `<button type="button" aria-label="${EN ? 'Slide ' + (i + 1) + ': ' : '第 ' + (i + 1) + ' 張：'}${s.dataset.name}">${s.dataset.name}</button>`).join('');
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
    const setPaused = p => { userPaused = p; pauseBtn.textContent = p ? '▶' : '❚❚'; pauseBtn.setAttribute('aria-label', p ? (EN ? 'Play carousel' : '播放輪播') : (EN ? 'Pause carousel' : '暫停輪播')); };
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
    const q = document.getElementById('post-q'), none = document.querySelector('.post-none');
    let k = 'all';
    const apply = () => {
      const terms = q ? q.value.trim().toLowerCase().split(/\s+/).filter(Boolean) : [];
      let shown = 0;
      posts.forEach(p => { const t = p.textContent.toLowerCase(); const ok = (k === 'all' || p.dataset.k.split(' ').includes(k)) && terms.every(w => t.includes(w)); p.hidden = !ok; if (ok) shown++; });
      if (none) none.hidden = shown > 0;
    };
    filter.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      filter.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
      k = b.dataset.k; apply();
    });
    if (q) q.addEventListener('input', apply);
  }

  const form = document.querySelector('form.contact');
  if (form) form.addEventListener('submit', e => {
    e.preventDefault();
    let ok = true;
    form.querySelectorAll('[required]').forEach(f => {
      const err = f.parentElement.querySelector('.err');
      const bad = !f.value.trim() || (f.type === 'email' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.value));
      if (err) err.textContent = bad ? (f.type === 'email' ? (EN ? 'Enter a valid work email' : '請輸入正確的公司信箱') : (EN ? 'This field is required' : '此欄必填')) : '';
      if (bad) ok = false;
    });
    if (!ok) return;
    form.innerHTML = EN ? '<p class="ok">Prototype only: nothing is sent. On the live site this connects to the Webflow form and shows “Thank you. We have received your enquiry and will reply within one business day.”</p>' : '<p class="ok">試作版不會真的送出。正式上線時，這裡會接 Webflow 表單，並顯示「已收到您的詢問，將於一個工作天內回覆」。</p>';
  });
  if (form) form.addEventListener('input', e => { const err = e.target.parentElement.querySelector('.err'); if (err) err.textContent = ''; });


  // 回到頁首
  const toTop = document.querySelector('.to-top');
  if (toTop) {
    const onScroll = () => { toTop.hidden = scrollY < 600; };
    addEventListener('scroll', onScroll, { passive: true }); onScroll();
    toTop.addEventListener('click', () => scrollTo({ top: 0, behavior: 'smooth' }));
  }

  // 「聯絡實驗室」打開線上諮詢
  document.querySelectorAll('.open-chat').forEach(b => b.addEventListener('click', () => {
    const box = document.querySelector('.chat-box'), fab = document.querySelector('.chat-fab');
    box.classList.add('show'); fab.setAttribute('aria-expanded', true);
  }));

  // 首頁「最新知識」：當月培訓／活動卡片排第一格，並隱藏最後一篇文章
  const latest = document.querySelector('.latest');
  if (latest) {
    const today = new Date().toISOString().slice(0, 10);
    const ev = [...latest.querySelectorAll('.post.event')].find(e => e.dataset.from <= today && today <= e.dataset.to);
    latest.querySelectorAll('.post.event').forEach(e => { e.hidden = e !== ev; });
    if (ev) { latest.prepend(ev); const arts = latest.querySelectorAll('.post.article'); arts[arts.length - 1].hidden = true; }
  }

  // 上傳區：拖曳或點選，列出已選檔案
  document.querySelectorAll('.drop-zone').forEach(zone => {
    const input = zone.querySelector('input'), list = zone.parentElement.querySelector('.file-list');
    let files = [];
    const render = () => { list.innerHTML = ''; files.forEach((f, i) => { const li = document.createElement('li'); li.textContent = `${f.name}（${Math.max(1, Math.round(f.size / 1024))} KB）`; const x = document.createElement('button'); x.type = 'button'; x.textContent = '×'; x.setAttribute('aria-label', (EN ? 'Remove ' : '移除 ') + f.name); x.onclick = () => { files.splice(i, 1); render(); }; li.append(x); list.append(li); }); };
    const add = fl => { files = files.concat([...fl]); render(); };
    input.addEventListener('change', () => { add(input.files); input.value = ''; });
    ['dragenter', 'dragover'].forEach(t => zone.addEventListener(t, e => { e.preventDefault(); zone.classList.add('over'); }));
    ['dragleave', 'drop'].forEach(t => zone.addEventListener(t, e => { e.preventDefault(); zone.classList.remove('over'); }));
    zone.addEventListener('drop', e => add(e.dataTransfer.files));
  });

  // 站內搜尋：第一次打開時載入 search-index.json，關鍵字全部符合才列出
  const sBtn = document.querySelector('.search-btn'), sPanel = document.querySelector('.search-panel');
  if (sBtn && sPanel) {
    const q = sPanel.querySelector('input'), out = sPanel.querySelector('.search-results');
    let idx = null;
    const esc = t => t.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const hl = (t, terms) => terms.reduce((s, w) => s.replace(new RegExp(w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi'), m => `<mark>${m}</mark>`), esc(t));
    const run = () => {
      const terms = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      if (!terms.length || !idx) { out.innerHTML = ''; return; }
      const hits = idx.map(r => { const hay = (r.title + ' ' + r.text).toLowerCase(); if (!terms.every(w => hay.includes(w))) return null; const score = terms.reduce((n, w) => n + (r.title.toLowerCase().includes(w) ? 3 : 1), 0); return { r, score }; }).filter(Boolean).sort((a, b) => b.score - a.score).slice(0, 8);
      if (!hits.length) { out.innerHTML = EN ? '<li class="empty">No results. Try another keyword, or <a href="#contact">contact the lab</a>.</li>' : '<li class="empty">找不到相關內容，試試其他關鍵字，或直接<a href="#contact">聯絡實驗室</a>。</li>'; return; }
      out.innerHTML = hits.map(({ r }) => { const t = r.text.toLowerCase(), i = Math.max(0, t.indexOf(terms[0]) - 20); const snip = r.text.slice(i, i + 80); return `<li><a href="${esc(r.url)}"><small>${esc(r.page)}</small><b>${hl(r.title, terms)}</b><span>${hl(snip, terms)}</span></a></li>`; }).join('');
    };
    const open = o => { sPanel.hidden = !o; sBtn.setAttribute('aria-expanded', o); if (o) { q.focus(); if (!idx) fetch('search-index.json').then(r => r.json()).then(d => { idx = d; run(); }).catch(() => { out.innerHTML = EN ? '<li class="empty">Search is temporarily unavailable.</li>' : '<li class="empty">搜尋暫時無法使用。</li>'; }); } };
    sBtn.addEventListener('click', () => open(sPanel.hidden));
    q.addEventListener('input', run);
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && !sPanel.hidden) { open(false); sBtn.focus(); } });
    out.addEventListener('click', e => { if (e.target.closest('a')) open(false); });
  }
}

// 關於我們：認證與資格分頁
document.querySelectorAll('.cr-tabs').forEach(tl => {
  const wrap = tl.parentElement;
  tl.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    tl.querySelectorAll('button').forEach(x => x.setAttribute('aria-selected', x === b));
    wrap.querySelectorAll('[data-p]').forEach(p => { p.hidden = p.dataset.p !== b.dataset.t; });
  });
});

// 目錄：捲動時標示目前所在段落
(() => {
  const nav = document.querySelector('.subnav .scroll'); if (!nav) return;
  const links = [...nav.querySelectorAll('a[href^="#"]')];
  const secs = links.map(a => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
  if (!secs.length) return;
  const mark = () => {
    const y = 160; let cur = null;
    for (const s of secs) { if (s.getBoundingClientRect().top - y <= 0) cur = s; }
    links.forEach(a => {
      const on = cur && a.getAttribute('href') === '#' + cur.id;
      a.classList.toggle('on', !!on);
      if (on) { a.setAttribute('aria-current', 'location'); const l = a.offsetLeft - nav.clientWidth / 2 + a.clientWidth / 2; if (Math.abs(nav.scrollLeft - l) > 40) nav.scrollLeft = l; }
      else a.removeAttribute('aria-current');
    });
  };
  let t; addEventListener('scroll', () => { cancelAnimationFrame(t); t = requestAnimationFrame(mark); }, { passive: true });
  mark();
})();
