(() => {
  const section = document.querySelector('[data-vipach-contact]');
  if (!section) return;
  const open = section.querySelector('[data-contact-open]');
  const form = section.querySelector('form');
  const note = section.querySelector('[role=status]');
  const send = form.querySelector('button[type=submit]');
  const params = new URLSearchParams(location.search);
  if (params.get('topic') === 'event') {
    const context = document.querySelector('[data-event-context]');
    if (context) context.hidden = false;
    const fallback = section.querySelector('[data-contact-fallback]');
    if (fallback) fallback.href += '?subject=' + fallback.dataset.eventSubject;
  }
  let ready = false;
  function endpoint() {
    const url = new URL(section.dataset.vipachContact);
    if (url.protocol !== 'https:' || url.hostname !== 'script.google.com' || !/^\/macros\/s\/[A-Za-z0-9_-]+\/exec$/.test(url.pathname)) throw Error('endpoint');
    return url.href;
  }
  const opts = {mode:'cors', cache:'no-store', referrerPolicy:'no-referrer', credentials:'omit'};
  if (section.dataset.release !== 'yes') {
    note.textContent = section.dataset.unavailable;
    return;
  }
  open.hidden = false;
  open.addEventListener('click', async () => {
    open.disabled = true;
    note.textContent = '';
    try {
      const probe = new URL(endpoint());
      probe.searchParams.set('capability', section.dataset.contactContext);
      const res = await fetch(probe,opts);
      const info = await res.json();
      if (!res.ok || info.ok !== true || info.communityContact !== 'v1') throw Error('unavailable');
      ready = true;
      form.hidden = false;
      open.hidden = true;
      form.elements.name.focus();
    } catch {
      note.textContent = section.dataset.unavailable;
      open.disabled = false;
    }
  });
  form.addEventListener('submit', async ev => {
    ev.preventDefault();
    if (!ready || send.disabled || !form.reportValidity()) return;
    send.disabled = true;
    note.textContent = section.dataset.waiting;
    const l=section.dataset.locale;
    const suffix=l==='hu'?'':'/'+l;
    const formData=new FormData(form);
    formData.set('form_language',l);
    formData.set('gdpr','accepted');
    formData.set('gdpr_accepted_at',new Date().toISOString());
    formData.set('gdpr_acceptance_text',section.dataset.acceptance);
    formData.set('privacy_version','vipach-community-2026-11-25-'+l);
    formData.set('page','https://www.vipach.at'+suffix+'/kapcsolat.html');
    formData.set('processing_context',section.dataset.contactContext);
    try{
      const res=await fetch(endpoint(),{...opts,method:'POST',body:new URLSearchParams(formData)});
      const receipt=await res.json();
      if (!res.ok || receipt.ok!==true || receipt.communityContact!=='v1') throw Error('unconfirmed');
      note.textContent=section.dataset.success;
      form.reset();
    } catch {
      note.textContent=section.dataset.pending;
    } finally {
      send.disabled=false;
    }
  });
})();
