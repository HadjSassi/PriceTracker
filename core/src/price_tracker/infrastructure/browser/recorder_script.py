RECORDER_SCRIPT = r"""
(() => {
  if (window.__priceTrackerInstalled) return;
  window.__priceTrackerInstalled = true;
  let hovered = null;
  const esc = (value) => window.CSS && CSS.escape ? CSS.escape(value) : value;
  const nth = (el) => {
    let i = 1;
    let sib = el;
    while ((sib = sib.previousElementSibling)) {
      if (sib.tagName === el.tagName) i += 1;
    }
    return i;
  };
  const selectorOf = (el) => {
    if (!(el instanceof Element)) return null;
    if (el.id) return `#${esc(el.id)}`;
    const parts = [];
    let cur = el;
    while (cur && cur.nodeType === 1 && parts.length < 6) {
      const tag = cur.tagName.toLowerCase();
      parts.unshift(`${tag}:nth-of-type(${nth(cur)})`);
      if (cur.id) {
        parts[0] = `#${esc(cur.id)}`;
        break;
      }
      cur = cur.parentElement;
    }
    return parts.join(' > ');
  };
  document.addEventListener('mousemove', (event) => {
    hovered = selectorOf(event.target);
  }, true);
  document.addEventListener('click', (event) => {
    const selector = selectorOf(event.target);
    if (selector) window.ptRecord({ action: 'click', selector });
  }, true);
  document.addEventListener('change', (event) => {
    const target = event.target;
    const isEditable =
      target instanceof HTMLInputElement ||
      target instanceof HTMLTextAreaElement ||
      target instanceof HTMLSelectElement;
    if (!isEditable) return;
    const selector = selectorOf(target);
    if (selector) {
      window.ptRecord({ action: 'fill', selector, value: target.value ?? '' });
    }
  }, true);
  document.addEventListener('keydown', (event) => {
    if (event.altKey && event.shiftKey && event.key.toLowerCase() === 'p') {
      event.preventDefault();
      if (hovered) window.ptRecord({ action: 'mark_price', selector: hovered });
    }
  }, true);
})();
"""


