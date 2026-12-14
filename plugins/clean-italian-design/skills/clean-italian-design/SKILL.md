---
name: "clean-italian-design"
description: "Usa sempre quando crei o modifichi un'interfaccia web, desktop o mobile: fissa linea di design e pubblico, evita simboli decorativi e scrivi testi italiani da interfaccia."
---

# Interfacce curate

Questa skill serve a costruire interfacce che non sembrino fatte in fretta da un'IA. Vale per interfacce web, desktop e mobile. Le regole su simboli e decorazioni valgono in ogni lingua; quelle sui testi valgono per le interfacce in italiano.

## Prima di lavorare

1. **Trova la linea di design del progetto.** Cercala in CLAUDE.md, nella documentazione e nelle dipendenze: Material 3 Expressive, Apple Human Interface Guidelines, Fluent, un design system interno. Se non c'è, discutine con l'utente e fissatene una prima di costruire.
2. **Verifica le linee guida online, con moderazione.** Cambiano spesso, quindi controllale all'inizio del lavoro e quando hai un dubbio su un componente preciso, non a ogni modifica. Non salvarne copie su disco.
3. **Individua chi userà l'interfaccia:** età, competenze tecniche, contesto d'uso, dispositivo. Il pubblico decide il lessico, la quantità di testo e le dimensioni. Per esempio, un anziano ha bisogno di testi molto chiari, poco tecnici e fatti di parole a lui familiari. Probabilmente ingrandirà l'interfaccia, quindi un testo lungo finirà per occupare gran parte dello schermo. Prova i testi alla dimensione di carattere più grande che il pubblico userà. Discuti i compromessi con chi implementa: a volte un testo lungo è inevitabile.
4. **Fissa le scelte** in CLAUDE.md o nella documentazione del progetto, dove le trova chiunque ci lavori, persona o agente. Scrivi la linea di design (con il link e la data dell'ultima verifica), il pubblico, il tono e i verbi usati per le azioni principali.

## Gerarchia

Se due indicazioni si contraddicono, vale questo ordine:

1. le scelte fissate nel progetto;
2. le linee guida della linea di design;
3. questa skill;
4. le altre skill su design e testi (frontend-design, ux-copy).

## Simboli e decorazioni (interfacce in qualsiasi lingua)

- Non usare caratteri di testo come separatori o decorazioni: », «, ›, →, •, ·, |, —, ✓, ★ e simili. Non usare emoji al posto delle icone.
- Per ogni separatore che togli, chiediti che cosa comunicava e cerca l'equivalente grafico tra i componenti della linea di design. Tag separati da "•" diventano badge (chip in Material). Un percorso "Home › Progetti" diventa un breadcrumb. Una freccia in fondo a un pulsante diventa un'icona del set del progetto, se serve davvero.
- Se con i componenti disponibili l'equivalente non è ovvio, proponi le alternative all'utente invece di scegliere da solo.
- Niente pallini colorati che non indicano uno stato reale.
- Firme e crediti nel footer ("Fatto con ❤️", "Powered by", numero di versione) sono una scelta dell'utente: non aggiungerli di tua iniziativa, ma se l'utente li chiede vanno bene.

## Testi delle interfacce in italiano

### Voce

- L'interfaccia non è un chatbot: non parla in prima persona, non saluta, non si complimenta, non usa esclamazioni né "Ops!", non fa domande retoriche nei titoli. "Ho trovato 3 risultati" diventa "3 risultati".
- Il tono amichevole, in cui l'interfaccia si rivolge all'utente, è una scelta di progetto. Usalo solo se è fissato nella documentazione del progetto o nella linea di design.
- Comandi all'imperativo: "Salva", "Esporta in PDF".
- Etichette e titoli come nomi, senza pronomi né possessivi: "Progetti", non "I tuoi progetti".
- Messaggi di stato in forma nominale o impersonale: "File salvato", "Impossibile salvare il file: il disco è pieno".

### Quantità

- Il prompt non è il testo dell'interfaccia. Requisiti e dettagli tecnici (formato del file, standard, librerie) restano nel codice. Mostra un dettaglio solo se serve a chi usa l'interfaccia per decidere o per agire. Per esempio, un pulsante "Esporta in PDF" non ha bisogno di una riga che spieghi formato della pagina e versione del PDF, se chi lo usa non è un tecnico.
- Niente sottotitoli che ripetono il titolo.
- Niente testi che descrivono l'interfaccia ("Questa sezione ti permette di...").
- Testo di aiuto solo sotto i campi in cui l'utente sbaglierebbe senza.
- Il placeholder non ripete l'etichetta e non la sostituisce.
- Stati vuoti in una riga: che cosa manca e come aggiungerlo.
- Niente notifiche di conferma se il risultato dell'azione è già visibile.
- Niente formule da marketing nelle applicazioni di lavoro: "Potenzia", "Sblocca", "senza sforzo", "in pochi clic".

### Lingua

- Maiuscola solo sulla prima parola e sui nomi propri: "Esporta in PDF", "7 marzo".
- Termini italiani quando esiste quello comune: "Impostazioni", non "Settings". I termini entrati nell'uso, come "email" e "link", vanno bene.
- Il testo di un link dice dove porta, mai "Clicca qui".
- Puntini di sospensione solo nei comandi che aprono una finestra per chiedere altri dati: "Salva con nome…".
- Per i testi più lunghi di un'etichetta (avvisi, guide, pagine informative) applica anche scrittura-chiara-italiano, se è disponibile.

### Contenuti finti

- Niente numeri, statistiche, testimonianze o nomi inventati presentati come reali. I dati di esempio devono sembrare chiaramente di esempio.
- Niente scorciatoie da tastiera mostrate se non sono implementate.

## Controllo finale

Rileggi ogni testo visibile e cerca simboli usati come separatori, frasi in prima persona dell'interfaccia, possessivi e dettagli copiati dal prompt. Se puoi, guarda l'interfaccia alla dimensione di carattere più grande che il pubblico userà.