(() => {
  const section = document.querySelector('[data-vipach-contact]');
  if (!section) return;
  const open = section.querySelector('[data-contact-open]');
  const form = section.querySelector('form');
  const note = section.querySelector('[role=status]');
  const send = form.querySelector('button[type=submit]');
  let ready = false;
  function endpoint() {
    const url = new URL(section.dataset.vipachContact);
    if (url.protocol !== 'https:' || url.hostname !== 'script.google.com' || !/^\/macros\/s\/[A-Za-z0-9_-]+\/exec$/.test(url.pathname)) throw Error('endpoint');
    return url.href;
  }
  const opts = {mode:'cors', cache:'no-store', referrerPolicy:'no-referrer', credentials:'omit'};
  open.hidden = false;
  open.addEventListener('click', async () => {
    open.disabled = true;
    note.textContent = '';
    if (section.dataset.release !== 'yes') {
      note.textContent = section.dataset.unavailable;
      open.disabled = false;
      return;
    }
    try {
      const res = await fetch(endpoint(),opts);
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
    formData.set('processing_context','vipach-community-contact-v1');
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
