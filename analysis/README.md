# CD44/HPV Audit Pipeline

Diese Pipeline reproduziert die CD44/HPV-Kernanalysen aus der Dissertation gegen die aktuelle CSV und schreibt einen Audit-Bericht, ohne Manuskriptdateien zu veraendern.

## Setup

```bash
python3 -m venv /tmp/promotion-audit-venv
source /tmp/promotion-audit-venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r analysis/requirements.txt
```

## Audit ausfuehren

Vom Repo-Root `/Users/mjuetz/Desktop/Promotion/manuscript`:

```bash
python analysis/run_cd44_hpv_audit.py \
  --data "context/Statisik/corrected_Daten_für Martin Kopie.csv" \
  --spec analysis/config/cd44_hpv_audit.json \
  --out results/cd44_hpv_audit
```

## Output

- `results/cd44_hpv_audit.md`: lesbarer Audit-Bericht fuer den Abgleich mit Manuskript und Bildmaterial.
- `results/cd44_hpv_audit.json`: strukturierte Vollausgabe je Check.
- `results/cd44_hpv_audit_tables/`: CSV-Details fuer Missingness, Kreuztabellen, Log-Rank, Cox und Diskrepanzen.

## Tests ausfuehren

```bash
python -m unittest discover -s analysis/tests
```

Der Smoke-Test in `analysis/tests/test_cd44_hpv_audit.py` verwendet die echte CSV und schreibt nur temporaere Output-Dateien.

## Audit-Regeln in v1

- Primärquelle ist `context/Statisik/corrected_Daten_für Martin Kopie.csv`.
- Der Import erwartet `;` als Separator und Dezimalkomma.
- Fehlwerte werden zentral als `NA` behandelt, wenn sie als leer, `-999` oder `-100` vorliegen.
- Alle Survival- und Cox-Auswertungen laufen als Complete-Case-Analysen auf den je Check benoetigten Variablen.
- `CD44Int01 × p16` wird als Proxy fuer die p53-beschriftete Abbildung gerechnet und deshalb im Audit als `not_verifiable` gegen das Originalbild markiert.
- Kaplan-Meier/Log-Rank, univariable Cox und multivariable Cox werden ueber die deklarative Spec in `analysis/config/cd44_hpv_audit.json` gesteuert.
- Fuer Tabelle 5-8 werden im Cox-Audit vor allem HR und 95%-KI gegen den Text abgeglichen; die dort berichteten p-Werte werden separat ueber die Log-Rank-Checks abgedeckt.
- Multivariable Modelle dokumentieren PH-Diagnostik via Schoenfeld-Residual-basiertem Test.

## Referenzen

- Altman DG, McShane LM, Sauerbrei W, Taube SE. Reporting recommendations for tumor marker prognostic studies (REMARK): explanation and elaboration. *BMC Medicine*. 2012;10(1):51. doi:10.1186/1741-7015-10-51
- Grambsch PM, Therneau TM. Proportional hazards tests and diagnostics based on weighted residuals. *Biometrika*. 1994;81(3):515-526. doi:10.1093/biomet/81.3.515
