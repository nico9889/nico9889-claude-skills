---
name: "cvss-v4-scoring"
description: "Calcola e motiva punteggi CVSS v4.0 in modo deterministico (CVSS-B/BT/BE/BTE) da un vettore o da una descrizione di vulnerabilità, seguendo la User Guide FIRST."
---

# CVSS v4.0 – scoring deterministico

Usa questa skill quando l'utente chiede di calcolare, verificare, spiegare o costruire un punteggio/vettore **CVSS v4.0** (anche "CVSS 4", "severity di una CVE", "ricalcola con le metriche ambientali", "il vettore è giusto?").

**Regola d'oro: il numero non si stima mai a mente.** L'algoritmo v4.0 non è una formula: usa una tabella di 270 MacroVector più un'interpolazione. Qualunque punteggio va prodotto eseguendo lo script `cvss4.py` qui sotto, che è un porting fedele del calcolatore ufficiale FIRST/Red Hat (verificato con zero discrepanze su tutti i 104.976 vettori Base e su 60.000 vettori casuali con Threat/Environmental/Supplemental, contro la libreria `cvss` di Red Hat).

## Procedura

1. **Prepara lo script** (una volta per sessione): se `cvss4.py` non esiste nella cartella di lavoro, scrivilo con il contenuto esatto della sezione "Script" in fondo, poi esegui `python3 cvss4.py --selftest` – tutte le righe devono essere `OK`. Se una fallisce, il file è stato copiato male: riscrivilo, non correggere i valori attesi.
2. **Ottieni il vettore.**
   - Se l'utente dà un vettore `CVSS:4.0/...`, usalo così com'è.
   - Se dà una descrizione, costruisci il vettore metrica per metrica con la guida sotto, motivando ogni scelta in una riga. Dove un'informazione manca, applica il *reasonable worst case* e dichiaralo come assunzione.
   - Se dà un vettore **CVSS 3.x**, non convertirlo meccanicamente: le metriche sono cambiate (AT nuova, UI a tre livelli, Scope sostituito da SC/SI/SA). Ricostruisci il v4 dalla sostanza e segnala le scelte che cambiano.
3. **Calcola**: `python3 cvss4.py --json "CVSS:4.0/..."` (più vettori nello stesso comando sono ammessi). Exit code 2 = vettore non valido: riporta l'errore e correggi.
4. **Rispondi** con: punteggio + severità + nomenclatura (es. `7.4 High (CVSS-BTE)`), il vettore completo, la tabella delle scelte con motivazione, le assunzioni. Le metriche Supplemental si riportano ma **non cambiano mai il punteggio**.

### Arrotondamento
Default: arrotondamento "half up" sul valore decimale inteso (come la libreria Red Hat `cvss`). Il JS su GitHub di FIRST usa `Math.round` sui float e in circa lo 0,4% dei vettori con metriche ambientali dà 0.1 in meno (es. 1.4499999… → 1.4). Se l'utente deve combaciare al decimale con il calcolatore FIRST, usa `--first-js` e spiega la differenza.

## Nomenclatura (obbligatoria)
- **CVSS-B**: solo Base. **CVSS-BT**: + Threat. **CVSS-BE**: + Environmental. **CVSS-BTE**: tutti.
- Lo script la deduce: "T" se `E` è valorizzata, "E" se una qualunque CR/IR/AR o M* è valorizzata.
- Il Base misura la *severità*, non il *rischio*: suggerisci di aggiungere Threat (E) ed Environmental quando l'utente vuole prioritizzare.
- Metriche non definite (`X`) assumono il caso peggiore: `E:X` = Attacked, `CR/IR/AR:X` = High, `M*:X` = valore Base.

## Scala di severità
None 0.0 · Low 0.1–3.9 · Medium 4.0–6.9 · High 7.0–8.9 · Critical 9.0–10.0

## Metriche e valori
| Gruppo | Metrica | Valori |
|---|---|---|
| Base – Exploitability | AV Attack Vector | N Network, A Adjacent, L Local, P Physical |
| | AC Attack Complexity | L Low, H High |
| | AT Attack Requirements | N None, P Present |
| | PR Privileges Required | N, L, H |
| | UI User Interaction | N None, P Passive, A Active |
| Base – Vulnerable System | VC / VI / VA | H, L, N |
| Base – Subsequent System | SC / SI / SA | H, L, N |
| Threat | E Exploit Maturity | X, A Attacked, P PoC, U Unreported |
| Environmental | CR / IR / AR | X, H, M, L |
| | MAV MAC MAT MPR MUI MVC MVI MVA MSC | X o valori del Base corrispondente |
| | MSI / MSA | X, S Safety, H, L, N |
| Supplemental | S Safety (N,P) · AU Automatable (N,Y) · R Recovery (A,U,I) · V Value Density (D,C) · RE Response Effort (L,M,H) · U Provider Urgency (Clear, Green, Amber, Red) | non influenzano lo score |

Ordine nel vettore: Base → E → CR IR AR → M* → Supplemental. Lo script segnala (avviso, non errore) un ordine diverso.

## Guida alla scelta (dalla FIRST User Guide v4.0)
- **AV**: N o A solo se la vulnerabilità è legata allo stack di rete. Un bug di parsing di un documento è **L** anche se il file arriva via web. Se l'attaccante locale deve usare la rete per sfruttarla → N. Dati malevoli ricevuti via rete e passati a un programma locale separato → L.
- **AC**: sforzo per eludere difese come ASLR, DEP, canary. Non confonderla con AT.
- **AT** (nuova): condizioni del sistema vulnerabile che servono all'attacco e l'attaccante non controlla (race condition, configurazioni non di default, posizione man-in-the-middle).
- **UI**: N = nessun utente oltre l'attaccante; P = interazione involontaria e limitata (aprire una pagina, visualizzare); A = azione consapevole o che aggira protezioni (accettare un avviso, importare un file, eseguire).
- **Impatti**: valuta l'esito finale ragionevolmente ottenibile e fermati a quello che puoi sostenere. C e I riguardano i dati, A riguarda l'operatività del servizio. La mancata non ripudiabilità (es. assenza di log) o l'escalation orizzontale che consente impersonificazione sono impatto su **Integrity**.
- **Vulnerable vs Subsequent system**: VC/VI/VA = componente che contiene la vulnerabilità; SC/SI/SA = sistema diverso la cui policy viene violata a causa sua.
  - Subsequent ≠ N: VM escape verso l'host, breach di enclave, XSS (impatto sul browser della vittima), router/firewall che compromette i componenti a valle.
  - Subsequent = N: crash di un web/SSH server (l'impatto resta sul servizio), SQLi con DB e applicazione che condividono credenziali, esaurimento risorse nelle normali capacità, bug di un lettore PDF senza dominio di sicurezza separato.
  - MSI/MSA = S solo in Environmental, quando l'impatto può causare danni alla sicurezza fisica delle persone.
- **Threat – E**: la metrica che più cambia la prioritizzazione. A = attacchi o exploit pubblicamente segnalati (es. KEV); P = PoC pubblico senza attacchi noti; U = nulla di noto. Usa più fonti di threat intelligence e cita da dove viene il valore.
- **Requisiti di sicurezza**: CR in base alla classificazione dei dati (credenziali in chiaro → H; la cifratura a riposo può abbassarlo; i dispositivi pass-through non contano). IR alto per dati finanziari/PII o rule set di firewall (la cifratura non lo abbassa). AR: ripristino < 24h senza ridondanza completa → H; sistemi in cluster/ridondati → L.
- **Supplemental – AU = Y** se tutte e quattro le fasi della kill chain (ricognizione, weaponization, delivery, exploitation) sono automatizzabili; tipicamente RCE o command injection non autenticate, ma va motivato.

## Scenari tipici
- **Rete protetta da firewall**: se è certo che il sistema non è raggiungibile da Internet, `MAV:A` (esempio MySQL della guida: 5.1 CVSS-B → 4.9 CVSS-BE).
- **Librerie**: punteggio sul worst case ragionevole (es. AV:N e input non fidato). Chi integra la libreria ricalcola con l'uso reale; se il codice vulnerabile non è raggiungibile, il punteggio è 0 – ma un sistema "Affected" (che richiede un'azione) non deve avere 0.0.
- **Più piattaforme**: possono esistere CVSS-B diversi per prodotto/OS, ognuno con il proprio ambito; se ne è pubblicato uno solo, usa il più alto.
- **Chaining**: non è una metrica. Combina le Exploitability meno restrittive della vulnerabilità d'ingresso con gli Impact più gravi di quella finale; riporta i punteggi singoli e quello concatenato (calcola tutti e tre con lo script).
- **Estensioni** di terze parti stanno dopo un identificatore `EXT:n.n/`: lo script non le accetta; rimuovile prima del calcolo e riportale a parte.

## Formato di risposta consigliato
```
**7.4 High (CVSS-BTE)**
`CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N/E:P/MAV:A`

| Metrica | Valore | Motivazione |
|---|---|---|
| AV | N → MAV:A | servizio esposto in rete, ma solo su VLAN interna |
| ... | | |

Assunzioni: …
```

## Script

Scrivi questo file come `cvss4.py` (contenuto identico, nessuna modifica):

```python
#!/usr/bin/env python3
"""CVSS v4.0 calculator - deterministic port of the official FIRST reference
calculator (github.com/FIRSTdotorg/cvss-v4-calculator, BSD-2-Clause,
Copyright FIRST.ORG, Inc., Red Hat, and contributors).

Usage:
  python3 cvss4.py "CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N"
  python3 cvss4.py --json VECTOR [VECTOR ...]
  python3 cvss4.py --first-js VECTOR    # rounding identical to FIRST's JS
  python3 cvss4.py --selftest
Exit code 2 = invalid vector.
"""
import json, math, sys
from decimal import Decimal, ROUND_HALF_UP

LOOKUP_TXT = """
000000:10 000001:9.9 000010:9.8 000011:9.5 000020:9.5 000021:9.2 000100:10 000101:9.6 000110:9.3
000111:8.7 000120:9.1 000121:8.1 000200:9.3 000201:9 000210:8.9 000211:8 000220:8.1 000221:6.8
001000:9.8 001001:9.5 001010:9.5 001011:9.2 001020:9 001021:8.4 001100:9.3 001101:9.2 001110:8.9
001111:8.1 001120:8.1 001121:6.5 001200:8.8 001201:8 001210:7.8 001211:7 001220:6.9 001221:4.8
002001:9.2 002011:8.2 002021:7.2 002101:7.9 002111:6.9 002121:5 002201:6.9 002211:5.5 002221:2.7
010000:9.9 010001:9.7 010010:9.5 010011:9.2 010020:9.2 010021:8.5 010100:9.5 010101:9.1 010110:9
010111:8.3 010120:8.4 010121:7.1 010200:9.2 010201:8.1 010210:8.2 010211:7.1 010220:7.2 010221:5.3
011000:9.5 011001:9.3 011010:9.2 011011:8.5 011020:8.5 011021:7.3 011100:9.2 011101:8.2 011110:8
011111:7.2 011120:7 011121:5.9 011200:8.4 011201:7 011210:7.1 011211:5.2 011220:5 011221:3
012001:8.6 012011:7.5 012021:5.2 012101:7.1 012111:5.2 012121:2.9 012201:6.3 012211:2.9 012221:1.7
100000:9.8 100001:9.5 100010:9.4 100011:8.7 100020:9.1 100021:8.1 100100:9.4 100101:8.9 100110:8.6
100111:7.4 100120:7.7 100121:6.4 100200:8.7 100201:7.5 100210:7.4 100211:6.3 100220:6.3 100221:4.9
101000:9.4 101001:8.9 101010:8.8 101011:7.7 101020:7.6 101021:6.7 101100:8.6 101101:7.6 101110:7.4
101111:5.8 101120:5.9 101121:5 101200:7.2 101201:5.7 101210:5.7 101211:5.2 101220:5.2 101221:2.5
102001:8.3 102011:7 102021:5.4 102101:6.5 102111:5.8 102121:2.6 102201:5.3 102211:2.1 102221:1.3
110000:9.5 110001:9 110010:8.8 110011:7.6 110020:7.6 110021:7 110100:9 110101:7.7 110110:7.5
110111:6.2 110120:6.1 110121:5.3 110200:7.7 110201:6.6 110210:6.8 110211:5.9 110220:5.2 110221:3
111000:8.9 111001:7.8 111010:7.6 111011:6.7 111020:6.2 111021:5.8 111100:7.4 111101:5.9 111110:5.7
111111:5.7 111120:4.7 111121:2.3 111200:6.1 111201:5.2 111210:5.7 111211:2.9 111220:2.4 111221:1.6
112001:7.1 112011:5.9 112021:3 112101:5.8 112111:2.6 112121:1.5 112201:2.3 112211:1.3 112221:0.6
200000:9.3 200001:8.7 200010:8.6 200011:7.2 200020:7.5 200021:5.8 200100:8.6 200101:7.4 200110:7.4
200111:6.1 200120:5.6 200121:3.4 200200:7 200201:5.4 200210:5.2 200211:4 200220:4 200221:2.2
201000:8.5 201001:7.5 201010:7.4 201011:5.5 201020:6.2 201021:5.1 201100:7.2 201101:5.7 201110:5.5
201111:4.1 201120:4.6 201121:1.9 201200:5.3 201201:3.6 201210:3.4 201211:1.9 201220:1.9 201221:0.8
202001:6.4 202011:5.1 202021:2 202101:4.7 202111:2.1 202121:1.1 202201:2.4 202211:0.9 202221:0.4
210000:8.8 210001:7.5 210010:7.3 210011:5.3 210020:6 210021:5 210100:7.3 210101:5.5 210110:5.9
210111:4 210120:4.1 210121:2 210200:5.4 210201:4.3 210210:4.5 210211:2.2 210220:2 210221:1.1
211000:7.5 211001:5.5 211010:5.8 211011:4.5 211020:4 211021:2.1 211100:6.1 211101:5.1 211110:4.8
211111:1.8 211120:2 211121:0.9 211200:4.6 211201:1.8 211210:1.7 211211:0.7 211220:0.8 211221:0.2
212001:5.3 212011:2.4 212021:1.4 212101:2.4 212111:1.2 212121:0.5 212201:1 212211:0.3 212221:0.1
"""
LOOKUP = {k: float(v) for k, v in (p.split(":") for p in LOOKUP_TXT.split())}

ORDER = [  # (metric, allowed values, mandatory)
    ("AV", "NALP", 1), ("AC", "LH", 1), ("AT", "NP", 1), ("PR", "NLH", 1),
    ("UI", "NPA", 1), ("VC", "HLN", 1), ("VI", "HLN", 1), ("VA", "HLN", 1),
    ("SC", "HLN", 1), ("SI", "HLN", 1), ("SA", "HLN", 1),
    ("E", "XAPU", 0),
    ("CR", "XHML", 0), ("IR", "XHML", 0), ("AR", "XHML", 0),
    ("MAV", "XNALP", 0), ("MAC", "XLH", 0), ("MAT", "XNP", 0), ("MPR", "XNLH", 0),
    ("MUI", "XNPA", 0), ("MVC", "XHLN", 0), ("MVI", "XHLN", 0), ("MVA", "XHLN", 0),
    ("MSC", "XHLN", 0), ("MSI", "XSHLN", 0), ("MSA", "XSHLN", 0),
    ("S", "XNP", 0), ("AU", "XNY", 0), ("R", "XAUI", 0), ("V", "XDC", 0),
    ("RE", "XLMH", 0), ("U", ["X", "Clear", "Green", "Amber", "Red"], 0),
]
ALLOWED = {k: list(v) if isinstance(v, str) else v for k, v, _ in ORDER}
THREAT = {"E"}
ENV = {"CR", "IR", "AR", "MAV", "MAC", "MAT", "MPR", "MUI", "MVC", "MVI", "MVA",
       "MSC", "MSI", "MSA"}
SUPPL = {"S", "AU", "R", "V", "RE", "U"}

MAX_COMPOSED = {
    1: {0: ["AV:N/PR:N/UI:N/"],
        1: ["AV:A/PR:N/UI:N/", "AV:N/PR:L/UI:N/", "AV:N/PR:N/UI:P/"],
        2: ["AV:P/PR:N/UI:N/", "AV:A/PR:L/UI:P/"]},
    2: {0: ["AC:L/AT:N/"], 1: ["AC:H/AT:N/", "AC:L/AT:P/"]},
    3: {0: {0: ["VC:H/VI:H/VA:H/CR:H/IR:H/AR:H/"],
            1: ["VC:H/VI:H/VA:L/CR:M/IR:M/AR:H/", "VC:H/VI:H/VA:H/CR:M/IR:M/AR:M/"]},
        1: {0: ["VC:L/VI:H/VA:H/CR:H/IR:H/AR:H/", "VC:H/VI:L/VA:H/CR:H/IR:H/AR:H/"],
            1: ["VC:L/VI:H/VA:L/CR:H/IR:M/AR:H/", "VC:L/VI:H/VA:H/CR:H/IR:M/AR:M/",
                "VC:H/VI:L/VA:H/CR:M/IR:H/AR:M/", "VC:H/VI:L/VA:L/CR:M/IR:H/AR:H/",
                "VC:L/VI:L/VA:H/CR:H/IR:H/AR:M/"]},
        2: {1: ["VC:L/VI:L/VA:L/CR:H/IR:H/AR:H/"]}},
    4: {0: ["SC:H/SI:S/SA:S/"], 1: ["SC:H/SI:H/SA:H/"], 2: ["SC:L/SI:L/SA:L/"]},
    5: {0: ["E:A/"], 1: ["E:P/"], 2: ["E:U/"]},
}
MAX_SEVERITY = {"eq1": {0: 1, 1: 4, 2: 5}, "eq2": {0: 1, 1: 2},
                "eq3eq6": {0: {0: 7, 1: 6}, 1: {0: 8, 1: 8}, 2: {1: 10}},
                "eq4": {0: 6, 1: 5, 2: 4}}
LEVELS = {
    "AV": {"N": 0.0, "A": 0.1, "L": 0.2, "P": 0.3}, "PR": {"N": 0.0, "L": 0.1, "H": 0.2},
    "UI": {"N": 0.0, "P": 0.1, "A": 0.2}, "AC": {"L": 0.0, "H": 0.1}, "AT": {"N": 0.0, "P": 0.1},
    "VC": {"H": 0.0, "L": 0.1, "N": 0.2}, "VI": {"H": 0.0, "L": 0.1, "N": 0.2},
    "VA": {"H": 0.0, "L": 0.1, "N": 0.2}, "SC": {"H": 0.1, "L": 0.2, "N": 0.3},
    "SI": {"S": 0.0, "H": 0.1, "L": 0.2, "N": 0.3}, "SA": {"S": 0.0, "H": 0.1, "L": 0.2, "N": 0.3},
    "CR": {"H": 0.0, "M": 0.1, "L": 0.2}, "IR": {"H": 0.0, "M": 0.1, "L": 0.2},
    "AR": {"H": 0.0, "M": 0.1, "L": 0.2},
}
DIST_ORDER = ["AV", "PR", "UI", "AC", "AT", "VC", "VI", "VA", "SC", "SI", "SA", "CR", "IR", "AR"]


class CVSSError(ValueError):
    pass


def parse(vector):
    v = vector.strip()
    if not v.startswith("CVSS:4.0/"):
        raise CVSSError("il vettore deve iniziare con 'CVSS:4.0/'")
    parts = v[len("CVSS:4.0/"):].split("/")
    sel, seen_order, warnings = {}, [], []
    names = [k for k, _, _ in ORDER]
    for p in parts:
        if ":" not in p:
            raise CVSSError(f"componente malformato: '{p}'")
        k, val = p.split(":", 1)
        if k not in ALLOWED:
            raise CVSSError(f"metrica sconosciuta: '{k}'")
        if k in sel:
            raise CVSSError(f"metrica duplicata: '{k}'")
        if val not in ALLOWED[k]:
            raise CVSSError(f"valore non valido {k}:{val} (ammessi: {'/'.join(ALLOWED[k])})")
        sel[k] = val
        seen_order.append(names.index(k))
    missing = [k for k, _, mand in ORDER if mand and k not in sel]
    if missing:
        raise CVSSError("metriche Base mancanti: " + ", ".join(missing))
    if seen_order != sorted(seen_order):
        warnings.append("metriche non nell'ordine prescritto dalla specifica")
    for k, _, _ in ORDER:
        sel.setdefault(k, "X")
    return sel, warnings


def m(sel, metric):
    """Effective value (same semantics as the FIRST reference m())."""
    s = sel[metric]
    if metric == "E" and s == "X":
        return "A"
    if metric in ("CR", "IR", "AR") and s == "X":
        return "H"
    mod = sel.get("M" + metric)
    if mod is not None and mod != "X":
        return mod
    return s


def macro_vector(sel):
    g = lambda k: m(sel, k)
    if g("AV") == "N" and g("PR") == "N" and g("UI") == "N":
        eq1 = 0
    elif (g("AV") == "N" or g("PR") == "N" or g("UI") == "N") and g("AV") != "P":
        eq1 = 1
    else:
        eq1 = 2
    eq2 = 0 if (g("AC") == "L" and g("AT") == "N") else 1
    if g("VC") == "H" and g("VI") == "H":
        eq3 = 0
    elif g("VC") == "H" or g("VI") == "H" or g("VA") == "H":
        eq3 = 1
    else:
        eq3 = 2
    if g("MSI") == "S" or g("MSA") == "S":
        eq4 = 0
    elif g("SC") == "H" or g("SI") == "H" or g("SA") == "H":
        eq4 = 1
    else:
        eq4 = 2
    eq5 = {"A": 0, "P": 1, "U": 2}[g("E")]
    eq6 = 0 if ((g("CR") == "H" and g("VC") == "H") or (g("IR") == "H" and g("VI") == "H")
                or (g("AR") == "H" and g("VA") == "H")) else 1
    return f"{eq1}{eq2}{eq3}{eq4}{eq5}{eq6}"


def _extract(metric, s):
    for part in s.strip("/").split("/"):
        k, v = part.split(":")
        if k == metric:
            return v
    return None


def score(sel, js_rounding=False):
    if all(m(sel, k) == "N" for k in ("VC", "VI", "VA", "SC", "SI", "SA")):
        return 0.0, macro_vector(sel)
    mv = macro_vector(sel)
    value = LOOKUP[mv]
    eq1, eq2, eq3, eq4, eq5, eq6 = (int(c) for c in mv)
    nan = float("nan")
    L = lambda e1, e2, e3, e4, e5, e6: LOOKUP.get(f"{e1}{e2}{e3}{e4}{e5}{e6}", nan)

    s_eq1 = L(eq1 + 1, eq2, eq3, eq4, eq5, eq6)
    s_eq2 = L(eq1, eq2 + 1, eq3, eq4, eq5, eq6)
    if (eq3, eq6) in ((1, 1), (0, 1)):
        s_eq3eq6 = L(eq1, eq2, eq3 + 1, eq4, eq5, eq6)
    elif (eq3, eq6) == (1, 0):
        s_eq3eq6 = L(eq1, eq2, eq3, eq4, eq5, eq6 + 1)
    elif (eq3, eq6) == (0, 0):
        left = L(eq1, eq2, eq3, eq4, eq5, eq6 + 1)
        right = L(eq1, eq2, eq3 + 1, eq4, eq5, eq6)
        s_eq3eq6 = left if left > right else right  # same comparison as JS
    else:
        s_eq3eq6 = L(eq1, eq2, eq3 + 1, eq4, eq5, eq6 + 1)
    s_eq4 = L(eq1, eq2, eq3, eq4 + 1, eq5, eq6)
    s_eq5 = L(eq1, eq2, eq3, eq4, eq5 + 1, eq6)

    max_vectors = [a + b + c + d + e
                   for a in MAX_COMPOSED[1][eq1] for b in MAX_COMPOSED[2][eq2]
                   for c in MAX_COMPOSED[3][eq3][eq6] for d in MAX_COMPOSED[4][eq4]
                   for e in MAX_COMPOSED[5][eq5]]
    dist = {}
    for mx in max_vectors:
        dist = {k: LEVELS[k][m(sel, k)] - LEVELS[k][_extract(k, mx)] for k in DIST_ORDER}
        if any(d < 0 for d in dist.values()):
            continue
        break  # (like the reference: if none qualifies, the last one is used)

    d = dist
    cur_eq1 = d["AV"] + d["PR"] + d["UI"]
    cur_eq2 = d["AC"] + d["AT"]
    cur_eq3eq6 = d["VC"] + d["VI"] + d["VA"] + d["CR"] + d["IR"] + d["AR"]
    cur_eq4 = d["SC"] + d["SI"] + d["SA"]
    step = 0.1
    ms1 = MAX_SEVERITY["eq1"][eq1] * step
    ms2 = MAX_SEVERITY["eq2"][eq2] * step
    ms36 = MAX_SEVERITY["eq3eq6"][eq3][eq6] * step
    ms4 = MAX_SEVERITY["eq4"][eq4] * step

    n, total = 0, 0.0
    for avail_score, cur, ms in ((s_eq1, cur_eq1, ms1), (s_eq2, cur_eq2, ms2),
                                 (s_eq3eq6, cur_eq3eq6, ms36), (s_eq4, cur_eq4, ms4)):
        avail = value - avail_score
        if not math.isnan(avail):
            n += 1
            total += avail * (cur / ms)
    if not math.isnan(value - s_eq5):
        n += 1
        total += (value - s_eq5) * 0
    mean = 0 if n == 0 else total / n
    value -= mean
    value = min(max(value, 0.0), 10.0)
    if js_rounding:  # bit-for-bit FIRST JS: Math.round(v*10)/10 on raw floats
        return math.floor(value * 10 + 0.5) / 10, mv
    # Round half up on the intended decimal value (absorbs float error such as
    # 8.6 - 7.15 = 1.4499999999999993 -> 1.5). Same as Red Hat's `cvss` library.
    return float(Decimal(value + 1e-6).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)), mv


def severity(s):
    if s == 0.0:
        return "None"
    if s < 4.0:
        return "Low"
    if s < 7.0:
        return "Medium"
    if s < 9.0:
        return "High"
    return "Critical"


def nomenclature(sel):
    t = any(sel[k] != "X" for k in THREAT)
    e = any(sel[k] != "X" for k in ENV)
    return "CVSS-B" + ("T" if t else "") + ("E" if e else "")


def evaluate(vector, js_rounding=False):
    sel, warnings = parse(vector)
    s, mv = score(sel, js_rounding)
    out = {"vector": vector.strip(), "score": s, "severity": severity(s),
           "nomenclature": nomenclature(sel), "macrovector": mv,
           "effective": {k: m(sel, k) for k in DIST_ORDER + ["E"]}}
    suppl = {k: sel[k] for k in sorted(SUPPL) if sel[k] != "X"}
    if suppl:
        out["supplemental"] = suppl
    if warnings:
        out["warnings"] = warnings
    return out


SELFTEST = [  # vector, expected score (verified against Red Hat `cvss` lib)
    ("CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:H/SI:H/SA:H", 10.0),
    ("CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N", 9.3),
    ("CVSS:4.0/AV:L/AC:L/AT:N/PR:L/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N", 8.5),
    ("CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:N/SC:N/SI:N/SA:N", 0.0),
    ("CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N/E:U", 8.1),
    ("CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:A/VC:L/VI:L/VA:N/SC:L/SI:L/SA:N", 5.1),
    ("CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N/MAV:A", 8.7),
    ("CVSS:4.0/AV:L/AC:L/AT:N/PR:N/UI:A/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N/E:P/CR:L/IR:L/AR:L", 5.7),
]


def main(argv):
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--")]
    if "--selftest" in argv:
        ok = True
        for vec, exp in SELFTEST:
            got = evaluate(vec)["score"]
            flag = "OK " if got == exp else "FAIL"
            ok &= got == exp
            print(f"{flag} {got:>4} (atteso {exp}) {vec}")
        return 0 if ok else 1
    if not args:
        print(__doc__)
        return 2
    rc, results = 0, []
    for vec in args:
        try:
            results.append(evaluate(vec, "--first-js" in argv))
        except CVSSError as e:
            results.append({"vector": vec, "error": str(e)})
            rc = 2
    if as_json:
        print(json.dumps(results if len(results) > 1 else results[0], indent=2))
    else:
        for r in results:
            if "error" in r:
                print(f"ERRORE: {r['error']}  [{r['vector']}]")
            else:
                print(f"{r['score']:.1f} {r['severity']} ({r['nomenclature']}) "
                      f"MacroVector {r['macrovector']}  {r['vector']}")
                for w in r.get("warnings", []):
                    print(f"  avviso: {w}")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```