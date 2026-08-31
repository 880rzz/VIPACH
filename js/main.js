// VIPACH — dependency-free accessible navigation and privacy-first forms
(() => {
  'use strict';

  const q = (s, root = document) => root.querySelector(s);
  const qa = (s, root = document) => Array.from(root.querySelectorAll(s));

  document.addEventListener('DOMContentLoaded', () => {
    const toggle = q('.menu-toggle');
    const nav = q('.nav-links');

    const setMenu = (open) => {
      if (!toggle || !nav) return;
      nav.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
      document.documentElement.classList.toggle('menu-open', open);
    };

    if (toggle && nav) {
      toggle.setAttribute('aria-expanded', 'false');
      toggle.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
      nav.addEventListener('click', (event) => {
        if (event.target.closest('a') && window.innerWidth <= 780) setMenu(false);
      });
    }

    qa('.has-sub > .top-link').forEach((control) => {
      control.addEventListener('click', (event) => {
        if (window.innerWidth > 780) return;
        const item = control.closest('.has-sub');
        if (!item) return;
        event.preventDefault();
        const open = !item.classList.contains('open');
        item.classList.toggle('open', open);
        if (control.tagName === 'BUTTON') control.setAttribute('aria-expanded', String(open));
      });
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') {
        setMenu(false);
        qa('.has-sub.open').forEach((item) => item.classList.remove('open'));
        toggle?.focus();
      }
    });

    // Static hosting: never fake a successful server submission.
    // Build a mailto draft locally instead; no form data is sent to a third party.
    qa('form[data-static-form]').forEach((form) => {
      form.addEventListener('submit', (event) => {
        event.preventDefault();
        if (!form.reportValidity()) return;
        const data = new FormData(form);
        const subject = `VIPACH kapcsolatfelvétel — ${data.get('name') || 'weboldal'}`;
        const body = Array.from(data.entries())
          .filter(([, value]) => String(value).trim())
          .map(([key, value]) => `${key}: ${value}`)
          .join('\n');
        window.location.href = `mailto:office@vipach.at?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      });
    });
  });
})();
