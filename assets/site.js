const menu = document.querySelector('#menu-toggle');
const nav = document.querySelector('#site-nav');
menu.addEventListener('click', () => {
  menu.setAttribute('aria-expanded', String(nav.classList.toggle('is-open')));
});
document.addEventListener('click', event => {
  for (const dropdown of nav.querySelectorAll('details[open]')) {
    if (!dropdown.contains(event.target)) dropdown.open = false;
  }
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape' || document.querySelector('dialog[open]')) return;
  const open = nav.querySelector('details[open]');
  if (open) {
    open.open = false;
    open.querySelector('summary').focus();
  } else if (nav.classList.contains('is-open')) {
    nav.classList.remove('is-open');
    menu.setAttribute('aria-expanded', 'false');
    menu.focus();
  }
});
const params = new URLSearchParams(location.search);
const siteRoot = new URL('../', document.currentScript.src);
const homePaths = [siteRoot.pathname, new URL('index.html', siteRoot).pathname];
if (params.get('company_category') === 'textile' && homePaths.includes(location.pathname)) {
  const textile = new URL('company/textile/', siteRoot);
  textile.hash = location.hash;
  location.replace(textile.href);
}
const panes = [...document.querySelectorAll('.gallery-pane')];
if (panes.length) {
  const category = params.get('cat') || 'All';
  const page = params.get('paged') || '1';
  const current = panes.find(pane => {
    const query = new URLSearchParams(pane.dataset.query);
    return (query.get('cat') || 'All') === category && (query.get('paged') || '1') === page;
  }) || panes[0];
  panes.forEach(pane => { pane.hidden = pane !== current; });
  document.querySelector('#gallery-pages').hidden = category !== 'All';
  for (const link of document.querySelectorAll('.section-index a')) {
    const query = new URL(link.href).searchParams;
    const match = link.closest('#gallery-pages')
      ? (query.get('paged') || '1') === page
      : (query.get('cat') || 'All') === category;
    if (match) link.setAttribute('aria-current', 'page');
  }
}
const preview = document.querySelector('#image-preview');
document.addEventListener('click', event => {
  const link = event.target.closest('.preview-image');
  if (!link || !preview.showModal) return;
  event.preventDefault();
  const img = preview.querySelector('img');
  img.src = link.href;
  img.alt = link.querySelector('img').alt;
  preview.showModal();
});
preview.querySelector('button').addEventListener('click', () => preview.close());
const inquiry = document.querySelector('#draft-form');
if (inquiry) {
  inquiry.elements.subject.value = params.get('subject') || '';
  inquiry.addEventListener('submit', event => {
    event.preventDefault();
    const fields = new FormData(inquiry);
    const body = [fields.get('message'), '', 'Name: '+fields.get('name'), 'Email: '+fields.get('email'), 'Phone: '+fields.get('phone')].join('\n');
    location.href = 'mailto:info@jkorin.com?subject='+encodeURIComponent(fields.get('subject'))+'&body='+encodeURIComponent(body);
    document.querySelector('#draft-result').textContent = 'Send the draft from your email app to complete your inquiry.';
  });
}
