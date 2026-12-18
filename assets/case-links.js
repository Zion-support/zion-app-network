// Share only known section names between editions, including after Back/Forward.
(() => {
  function localizeLinks() {
    const section = document.getElementById(location.hash.slice(1));
    const hash = section && section.matches('main section, #main, main nav#case-list.case-menu') ? section.id : '';
    for (const a of document.querySelectorAll('.languages a')) a.hash = hash;
  }
  localizeLinks();
  window.addEventListener('hashchange', localizeLinks);
  window.addEventListener('pageshow', localizeLinks);
})();
