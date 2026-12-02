(() => {
  const key = 'laboratorio-python-theme';
  const root = document.documentElement;
  let choice = 'system';

  try {
    const saved = localStorage.getItem(key);
    if (saved === 'light' || saved === 'dark') choice = saved;
  } catch {
    // Il selettore funziona anche senza memoria locale.
  }

  function applyTheme() {
    if (choice === 'system') {
      delete root.dataset.theme;
    } else {
      root.dataset.theme = choice;
    }
  }

  applyTheme();

  document.addEventListener('DOMContentLoaded', () => {
    const picker = document.querySelector('#tema');
    picker.value = choice;
    picker.addEventListener('change', () => {
      choice = picker.value;
      applyTheme();
      try {
        localStorage.setItem(key, choice);
      } catch {
        // Il tema resta attivo per la pagina aperta.
      }
    });
    picker.closest('label').hidden = false;
  });
})();
