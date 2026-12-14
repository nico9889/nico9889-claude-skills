# Skill di Nicola per Claude

Marketplace di plugin per Claude Code con le skill scritte da [Nicola (nico9889)](https://github.com/nico9889). Ogni skill è un plugin a sé, quindi si installa solo quello che serve.

| Plugin | A cosa serve | Lingua |
| --- | --- | --- |
| [clean-italian-design](plugins/clean-italian-design) | Interfacce web, desktop e mobile curate: linea di design e pubblico fissati, niente simboli decorativi, testi italiani da interfaccia | Italiano |
| [conventional-commit](plugins/conventional-commit) | Messaggi di commit secondo Conventional Commits 1.0.0 e creazione del commit | Inglese |
| [commit-versioning](plugins/commit-versioning) | Versione calcolata dai Conventional Commits e dai tag git, release tramite tag; script Python, integrazione Gradle/Android e workflow GitHub Actions | Inglese |
| [cvss-v4-scoring](plugins/cvss-v4-scoring) | Punteggi CVSS v4.0 deterministici (CVSS-B/BT/BE/BTE) da un vettore o da una descrizione | Italiano |

## Installazione in Claude Code

Aggiungi il marketplace:

```
/plugin marketplace add nico9889/nico9889-claude-skills
```

Installa i plugin che ti servono:

```
/plugin install clean-italian-design@nico9889-skills
/plugin install conventional-commit@nico9889-skills
/plugin install commit-versioning@nico9889-skills
/plugin install cvss-v4-scoring@nico9889-skills
```

## Uso in Claude (app e web)

Ogni skill è una cartella in `plugins/<nome>/skills/<nome>/`. Comprimi la cartella in un file zip e caricalo dalle impostazioni delle skill di Claude.

## Struttura

```
.claude-plugin/marketplace.json        elenco dei plugin
plugins/<nome>/.claude-plugin/plugin.json
plugins/<nome>/skills/<nome>/SKILL.md  la skill, con eventuali script e riferimenti
```

## Note

- `clean-italian-design` rimanda a una skill di scrittura chiara in italiano per i testi lunghi, se disponibile; funziona anche senza.
- `cvss-v4-scoring` contiene un porting in Python del calcolatore di riferimento FIRST CVSS v4.0, distribuito con licenza BSD 2-Clause. L'avviso è nel file [LICENSE](LICENSE).

## Licenza

[MIT](LICENSE), © 2026 Nicola (nico9889). Puoi usare, modificare e ridistribuire le skill a patto di mantenere l'avviso di copyright e la licenza.
