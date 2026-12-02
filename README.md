# Laboratorio di programmazione Python

## Edizioni

L'anno in `edizione.txt` è quello che si apre dal link in Teaching. Con `2026-27` si apre `/laboratorio-python/2026-27/`. Un anno nuovo parte con gli elenchi di lezioni ed esercitazioni vuoti.

Ogni anno con un `materiali.json` dentro `edizioni/<anno>/` ha una sua pagina pubblica. Per aprirla basta cambiare l'anno nell'URL.

## Materiali

Per partire da zero basta creare `materiali.json` nella cartella dell'anno con `{"lezioni": [], "esercitazioni": []}`.

I notebook vanno in `edizioni/<anno>/notebooks/`. Per ciascuno, aggiungere una voce in `lezioni` o `esercitazioni` dentro `materiali.json` con `titolo`, `descrizione`, `data` (`AAAA-MM-GG`) e `file` (il nome del notebook). Sul sito compaiono solo le voci elencate, nello stesso ordine del file.

Libri, videocorsi e strumenti stanno in `link-utili.json` e sono gli stessi per tutti gli anni.

I pulsanti "Apri in Colab" puntano ai notebook pubblici su GitHub. Le bozze e i materiali riservati vanno tenuti fuori dalla repo pubblica.

## Pubblicazione

GitHub Pages si attiva una volta sola.

1. In **Settings > Pages**, scegliere **GitHub Actions** come sorgente.
2. In **Settings > Secrets and variables > Actions > Variables**, aggiungere `PUBBLICA_SITO` con valore `true`.
3. In **Actions > Sito del laboratorio**, avviare il workflow su `main` con **Run workflow**.

Da lì in poi GitHub aggiorna il sito a ogni push su `main`. Il link da mettere sotto "Course website" in Teaching è quello senza anno.

Per una copia del sito, aprire l'ultima esecuzione riuscita in **Actions > Sito del laboratorio** e scaricare `sito` da **Artifacts**.
