for (const link of document.querySelectorAll('a[href^="#"][target="_self"]')) {
  const sezione = document.getElementById(link.hash.slice(1));
  if (!sezione) continue;

  link.addEventListener("click", (evento) => {
    if (evento.defaultPrevented || evento.button !== 0 ||
        evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) return;

    evento.preventDefault();
    sezione.focus({ preventScroll: true });
    sezione.scrollIntoView();

    if (window.location.href.includes("#")) {
      const indirizzo = window.location.href.split("#")[0];
      window.history.replaceState(window.history.state, "", indirizzo);
    }
  });
}
