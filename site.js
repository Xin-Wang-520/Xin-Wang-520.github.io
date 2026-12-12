const chinese = document.documentElement.lang.startsWith('zh');
const languageSwitch = document.querySelector('.language-switch');
if (languageSwitch) {
  const target = new URL(languageSwitch.href);
  if (location.hash) target.hash = location.hash;
  languageSwitch.href = target.href;
  try {
    if (!chinese && localStorage.getItem('site-language') === 'zh') {
      location.replace(target.href);
    }
  } catch { /* Navigation also works with browser storage disabled. */ }
  languageSwitch.addEventListener('click', () => {
    try { localStorage.setItem('site-language', chinese ? 'en' : 'zh'); } catch {}
    const translated = new URL(languageSwitch.href);
    translated.hash = location.hash;
    languageSwitch.href = translated.href;
  });
}

const filter = document.getElementById('paper-filter');
if (filter) {
  const groups = Array.from(document.querySelectorAll('.year-group'));
  const count = document.getElementById('paper-count');
  const indexedGroups = groups.map(group => ({
    group,
    items: Array.from(group.querySelectorAll('.paper-item'), item => ({
      item,
      text: (group.dataset.year + ' ' + item.textContent + ' ' +
        (item.querySelector('h3 a')?.href || '')).toLowerCase().replace(/\s+/g, ' ')
    }))
  }));
  function filterPapers() {
    const terms = filter.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let matches = 0;
    for (const { group, items } of indexedGroups) {
      let visible = 0;
      for (const { item, text } of items) {
        item.hidden = !terms.every(term => text.includes(term));
        if (!item.hidden) visible++;
      }
      group.hidden = visible === 0;
      matches += visible;
    }
    if (!terms.length) {
      count.textContent = '';
    } else if (matches) {
      count.textContent = chinese ? '找到 ' + matches + ' 篇论文' : matches + (matches === 1 ? ' publication found' : ' publications found');
    } else {
      count.textContent = chinese ? '没有找到匹配的论文，请试试其他关键词。' : 'No matches. Try another keyword.';
    }
  }
  document.getElementById('paper-filter-controls').hidden = false;
  filter.addEventListener('input', filterPapers);
  filterPapers();
}

const lightbox = document.querySelector('.lightbox');
if (lightbox && typeof lightbox.showModal === 'function') {
  const figure = lightbox.querySelector('figure');
  document.querySelectorAll('.photo-link').forEach(link => {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const image = new Image();
      image.src = link.href;
      image.alt = link.dataset.fullAlt || link.querySelector('img').alt;
      const caption = link.closest('figure').querySelector('figcaption').cloneNode(true);
      figure.replaceChildren(image, caption);
      lightbox.showModal();
    });
  });
  lightbox.addEventListener('click', event => {
    if (event.target !== lightbox) return;
    const box = lightbox.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right ||
        event.clientY < box.top || event.clientY > box.bottom) lightbox.close();
  });
}
