// SDET Daily: the site's only script. Settings, search, menus, contents, progress. No framework, no tracking.
(() => {
  'use strict';
  const root = document.documentElement;
  const KEY = 'sdet-daily:v1';
  const quiet = () => undefined; // a video the browser will not autoplay just stays on its poster
  const base = root.dataset.base || './';
  const load = () => {
    try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch { return {}; }
  };
  const save = (s) => { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* private mode: settings last this visit */ } };
  let state = load();
  // Google Analytics events, only when the site has GA4 (site.json) and usage stats are on in Settings
  const track = (name, params = {}) => { if (typeof window.gtag === 'function' && state.analytics !== 'off') window.gtag('event', name, params); };
  state.done ??= [];

  // ---- settings (applied before paint by the inline head script; this keeps them in step)
  const defaults = JSON.parse(root.dataset.defaults || '{}'); // from site.json, written by the build
  const apply = () => {
    Object.entries(defaults).forEach(([k, v]) => { root.dataset[k] = state[k] || v; });
    const reduce = state.motion === 'reduce' ||
      (state.motion !== 'full' && matchMedia('(prefers-reduced-motion: reduce)').matches);
    document.querySelectorAll('video[data-hero]').forEach((v) => { if (reduce) v.pause(); else v.play().catch(quiet); });
  };
  const settings = document.getElementById('settings');
  const openers = document.querySelectorAll('[data-open-settings]');
  const setOpen = (dlg, open) => { if (open) dlg.showModal(); else dlg.close(); };
  openers.forEach((b) => b.addEventListener('click', () => setOpen(settings, true)));
  settings?.addEventListener('click', (e) => { if (e.target === settings) setOpen(settings, false); });
  settings?.querySelectorAll('input[type=radio]').forEach((r) => {
    r.checked = (state[r.name] || r.dataset.default) === r.value;
    r.addEventListener('change', () => {
      state[r.name] = r.value; save(state); apply();
      if (r.name === 'analytics' && typeof window.gtag === 'function') {
        window.gtag('consent', 'update', { analytics_storage: r.value === 'off' ? 'denied' : 'granted' });
      }
      track('settings_change', { setting: r.name, value: r.value });
    });
  });
  settings?.querySelector('[data-reset]')?.addEventListener('click', () => {
    if (confirm('Clear every day you marked as done?')) { state.done = []; save(state); progress(); }
  });
  settings?.querySelector('[data-export]')?.addEventListener('click', () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([JSON.stringify({ done: state.done }, null, 2)], { type: 'application/json' }));
    a.download = 'sdet-daily-progress.json'; a.click(); URL.revokeObjectURL(a.href);
  });

  // ---- progress: days marked done, the sidebar ticks, "Continue day N", the level bars
  const progress = () => {
    const done = new Set(state.done);
    document.querySelectorAll('[data-day-link]').forEach((a) => a.classList.toggle('is-done', done.has(+a.dataset.dayLink)));
    document.querySelectorAll('[data-mark-done]').forEach((b) => {
      const on = done.has(+b.dataset.markDone);
      b.setAttribute('aria-pressed', String(on));
      b.querySelector('[data-label]').textContent = on ? 'Done' : 'Mark as done';
    });
    document.querySelectorAll('[data-level-bar]').forEach((bar) => {
      const [first, last, out] = bar.dataset.levelBar.split(',').map(Number);
      const n = state.done.filter((d) => d >= first && d <= last).length;
      bar.style.setProperty('--p', String(out ? n / (last - first + 1) : 0));
      const count = bar.parentElement?.querySelector('[data-count]'); if (count) count.textContent = `${n} of ${last - first + 1} done`;
    });
    const cont = document.querySelector('[data-continue]');
    if (cont) {
      const latest = +cont.dataset.continue;
      const next = Array.from({ length: latest }, (_, i) => i + 1).find((d) => !done.has(d));
      if (state.done.length && next) {
        cont.href = `${base}day/${String(next).padStart(3, '0')}/`;
        cont.querySelector('[data-label]').textContent = `Continue with day ${next}`;
      }
    }
  };
  document.querySelectorAll('[data-mark-done]').forEach((b) => b.addEventListener('click', () => {
    const n = +b.dataset.markDone;
    const marking = !state.done.includes(n);
    state.done = marking ? [...state.done, n].sort((a, c) => a - c) : state.done.filter((d) => d !== n);
    save(state); progress();
    track(marking ? 'lesson_done' : 'lesson_undone', { day: n });
  }));

  // ---- Levels menu (disclosure) and the phone drawers
  document.querySelectorAll('[data-disclosure]').forEach((btn) => {
    const panel = document.getElementById(btn.getAttribute('aria-controls'));
    const set = (open) => { btn.setAttribute('aria-expanded', String(open)); panel.hidden = !open; };
    btn.addEventListener('click', () => set(btn.getAttribute('aria-expanded') !== 'true'));
    document.addEventListener('click', (e) => { if (!btn.contains(e.target) && !panel.contains(e.target)) set(false); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !panel.hidden) { set(false); btn.focus(); } });
  });
  document.querySelectorAll('[data-drawer]').forEach((btn) => {
    const dlg = document.getElementById(btn.dataset.drawer);
    btn.addEventListener('click', () => setOpen(dlg, true));
    dlg.addEventListener('click', (e) => { if (e.target === dlg || e.target.closest('a')) setOpen(dlg, false); });
  });

  // ---- search palette over every released day (⌘K, Ctrl+K or /)
  const palette = document.getElementById('search');
  const input = palette?.querySelector('input');
  const list = palette?.querySelector('[role=listbox]');
  let days = null; let hits = []; let active = 0;
  const norm = (s) => s.toLowerCase().normalize('NFKD');
  const render = () => {
    list.replaceChildren(...hits.slice(0, 12).map((d, i) => {
      const li = document.createElement('li');
      li.id = `hit-${d.day}`; li.setAttribute('role', 'option'); li.setAttribute('aria-selected', String(i === active));
      const a = document.createElement('a');
      a.href = `${base}day/${String(d.day).padStart(3, '0')}/`;
      a.innerHTML = '<span class="hit-day"></span><span class="hit-title"></span><span class="hit-meta"></span>';
      a.children[0].textContent = `Day ${d.day}`;
      a.children[1].textContent = d.title;
      a.children[2].textContent = `${d.level} · ${d.module}`;
      li.append(a); return li;
    }));
    input.setAttribute('aria-activedescendant', hits[active] ? `hit-${hits[active].day}` : '');
    palette.querySelector('[data-empty]').hidden = hits.length > 0 || !input.value;
  };
  const search = () => {
    const q = norm(input.value.trim());
    const n = Number(q.replace(/^day\s*/, ''));
    hits = !q ? days.slice(-8).reverse() : days.filter((d) =>
      (Number.isInteger(n) && n > 0 ? d.day === n : false) ||
      norm(`${d.title} ${d.hook} ${d.learn} ${d.module} ${d.level}`).includes(q));
    active = 0; render();
  };
  const openSearch = async () => {
    if (!palette) return;
    days ??= await fetch(`${base}days.json`).then((r) => r.json());
    setOpen(palette, true); input.value = ''; search(); input.focus();
  };
  document.querySelectorAll('[data-open-search]').forEach((b) => b.addEventListener('click', openSearch));
  document.addEventListener('keydown', (e) => {
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName) || document.activeElement?.isContentEditable;
    if ((e.key === 'k' && (e.metaKey || e.ctrlKey)) || (e.key === '/' && !typing)) { e.preventDefault(); openSearch(); }
  });
  input?.addEventListener('input', search);
  input?.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); active = (active + (e.key === 'ArrowDown' ? 1 : -1) + Math.min(hits.length, 12)) % Math.max(1, Math.min(hits.length, 12)); render();
      document.getElementById(`hit-${hits[active]?.day}`)?.scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter' && hits[active]) {
      track('search', { search_term: input.value.trim(), day: hits[active].day });
      location.href = `${base}day/${String(hits[active].day).padStart(3, '0')}/`;
    }
  });
  palette?.addEventListener('click', (e) => { if (e.target === palette) setOpen(palette, false); });

  // ---- all-days filters
  const filters = document.querySelector('[data-filters]');
  if (filters) {
    const rows = document.querySelectorAll('[data-row]');
    const run = () => {
      const q = norm(filters.querySelector('[name=q]').value.trim());
      const lv = filters.querySelector('[name=level]').value;
      let shown = 0;
      rows.forEach((r) => {
        const ok = (!lv || r.dataset.level === lv) && (!q || norm(r.textContent).includes(q));
        r.hidden = !ok; shown += ok ? 1 : 0;
      });
      filters.querySelector('[data-shown]').textContent = `${shown} ${shown === 1 ? 'day' : 'days'}`;
    };
    filters.addEventListener('input', run); run();
  }

  // ---- copy buttons on code
  document.querySelectorAll('.chapter pre').forEach((pre) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'copy'; b.textContent = 'Copy'; b.setAttribute('aria-label', 'Copy this code');
    b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(pre.querySelector('code').innerText); b.textContent = 'Copied'; }
      catch { b.textContent = 'Press Ctrl+C'; }
      setTimeout(() => { b.textContent = 'Copy'; }, 1600);
    });
    pre.append(b);
  });

  // ---- on this page: the heading in view is lit
  const toc = document.querySelectorAll('[data-toc] a');
  if (toc.length && 'IntersectionObserver' in window) {
    const byId = new Map([...toc].map((a) => [a.hash.slice(1), a]));
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      if (e.isIntersecting) { toc.forEach((a) => a.removeAttribute('aria-current')); byId.get(e.target.id)?.setAttribute('aria-current', 'true'); }
    }), { rootMargin: '-20% 0px -70% 0px' });
    byId.forEach((_, id) => { const h = document.getElementById(id); if (h) io.observe(h); });
  }

  // ---- the current day stays in view in the sidebar
  document.querySelector('.sidebar [aria-current=page]')?.scrollIntoView({ block: 'center' });

  // ---- over the film the header is clear; once the page scrolls it turns to glass
  const head = document.querySelector('.site-head');
  if (head && document.body.classList.contains('home')) {
    const onScroll = () => { head.classList.toggle('is-scrolled', scrollY > 24); };
    addEventListener('scroll', onScroll, { passive: true }); onScroll();
  }

  // ---- the hero film: a pause button (it loops past 5 s), and it rests under reduced motion
  const pauseBtn = document.querySelector('[data-hero-pause]');
  const film = document.querySelector('video[data-hero]');
  film?.addEventListener('playing', () => { film.classList.add('is-playing'); });
  if (film && !film.paused && film.readyState > 2) film.classList.add('is-playing');
  pauseBtn?.addEventListener('click', () => {
    if (!film) return;
    if (film.paused) { film.play().catch(quiet); pauseBtn.setAttribute('aria-label', 'Pause the background video'); }
    else { film.pause(); pauseBtn.setAttribute('aria-label', 'Play the background video'); }
    pauseBtn.classList.toggle('is-paused', film.paused);
  });

  // ---- a day's video: the YouTube player loads only when asked (no third-party request before the click)
  document.querySelectorAll('[data-yt]').forEach((box) => {
    box.querySelector('button')?.addEventListener('click', () => {
      const f = document.createElement('iframe');
      f.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(box.dataset.yt)}?autoplay=1&rel=0`;
      f.title = 'Video lesson'; f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true;
      box.replaceChildren(f); f.focus();
      track('video_play', { day: Number(box.dataset.day), video: 'full' });
    });
  });

  // ---- what people click to watch: each platform's short, per day
  document.querySelectorAll('[data-track]').forEach((a) => a.addEventListener('click', () => {
    track(a.dataset.track, { platform: a.dataset.platform, day: Number(a.dataset.day) });
  }));
  document.querySelectorAll('a[rel=me]').forEach((a) => a.addEventListener('click', () => track('follow_click', { platform: a.textContent.trim() })));

  matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', apply);
  apply(); progress();
})();
