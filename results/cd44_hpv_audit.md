# CD44/HPV Audit Report

## 1. Datenbasis und Missingness je Analyse

- Quelle: `/Users/mjuetz/Desktop/Promotion/manuscript/context/Statisik/corrected_Daten_für Martin Kopie.csv` mit Trenner `;`, Dezimalkomma und Fehlwertcodes `<empty>, -100, -999`.
- Beobachtungen insgesamt: 221. CD44 auswertbar: 195, fehlend: 26.

| Check | Kategorie | Basis-N | Complete-Case-N | Ausgeschlossen | Pflichtspalten |
| --- | --- | ---: | ---: | ---: | --- |
| ct_cd44_hpv16 | crosstabs | 221 | 195 | 26 | CD44Int01, HPV16 |
| ct_cd44_p16_proxy_for_p53 | crosstabs | 221 | 191 | 30 | CD44Int01, p16 |
| ct_cd44_lrrk | crosstabs | 221 | 195 | 26 | CD44Int01, LRRK |
| lr_all_lrc | logrank | 221 | 195 | 26 | lrrtime, LRRK, CD44Int01 |
| lr_hpvneg_lrc | logrank | 143 | 130 | 13 | lrrtime, LRRK, CD44Int01 |
| lr_hpvpos_lrc | logrank | 72 | 65 | 7 | lrrtime, LRRK, CD44Int01 |
| lr_all_dm | logrank | 221 | 195 | 26 | mettime, Fernmetastasen, CD44Int01 |
| lr_hpvneg_dm | logrank | 143 | 130 | 13 | mettime, Fernmetastasen, CD44Int01 |
| lr_hpvpos_dm | logrank | 72 | 65 | 7 | mettime, Fernmetastasen, CD44Int01 |
| lr_all_os | logrank | 221 | 195 | 26 | todtime, Tod, CD44Int01 |
| lr_hpvneg_os | logrank | 143 | 130 | 13 | todtime, Tod, CD44Int01 |
| lr_hpvpos_os | logrank | 72 | 65 | 7 | todtime, Tod, CD44Int01 |
| lr_oro_lrc | logrank | 126 | 113 | 13 | lrrtime, LRRK, CD44Int01 |
| lr_oro_hpvneg_lrc | logrank | 63 | 58 | 5 | lrrtime, LRRK, CD44Int01 |
| lr_oro_hpvpos_lrc | logrank | 60 | 55 | 5 | lrrtime, LRRK, CD44Int01 |
| lr_oro_dm | logrank | 126 | 113 | 13 | mettime, Fernmetastasen, CD44Int01 |
| lr_oro_hpvneg_dm | logrank | 63 | 58 | 5 | mettime, Fernmetastasen, CD44Int01 |
| lr_oro_hpvpos_dm | logrank | 60 | 55 | 5 | mettime, Fernmetastasen, CD44Int01 |
| lr_oro_os | logrank | 126 | 113 | 13 | todtime, Tod, CD44Int01 |
| lr_oro_hpvneg_os | logrank | 63 | 58 | 5 | todtime, Tod, CD44Int01 |
| lr_oro_hpvpos_os | logrank | 60 | 55 | 5 | todtime, Tod, CD44Int01 |
| uv_all_lrc | univariable_cox | 221 | 195 | 26 | lrrtime, LRRK, CD44Int01 |
| uv_hpvneg_lrc | univariable_cox | 143 | 130 | 13 | lrrtime, LRRK, CD44Int01 |
| uv_all_dm | univariable_cox | 221 | 195 | 26 | mettime, Fernmetastasen, CD44Int01 |
| uv_hpvneg_dm | univariable_cox | 143 | 130 | 13 | mettime, Fernmetastasen, CD44Int01 |
| uv_all_os | univariable_cox | 221 | 195 | 26 | todtime, Tod, CD44Int01 |
| uv_hpvneg_os | univariable_cox | 143 | 130 | 13 | todtime, Tod, CD44Int01 |
| uv_hpvpos_lrc | univariable_cox | 72 | 65 | 7 | lrrtime, LRRK, CD44Int01 |
| uv_hpvpos_dm | univariable_cox | 72 | 65 | 7 | mettime, Fernmetastasen, CD44Int01 |
| uv_hpvpos_os | univariable_cox | 72 | 65 | 7 | todtime, Tod, CD44Int01 |
| uv_oro_lrc | univariable_cox | 126 | 113 | 13 | lrrtime, LRRK, CD44Int01 |
| uv_oro_hpvneg_lrc | univariable_cox | 63 | 58 | 5 | lrrtime, LRRK, CD44Int01 |
| uv_oro_hpvpos_lrc | univariable_cox | 60 | 55 | 5 | lrrtime, LRRK, CD44Int01 |
| uv_oro_dm | univariable_cox | 126 | 113 | 13 | mettime, Fernmetastasen, CD44Int01 |
| uv_oro_hpvneg_dm | univariable_cox | 63 | 58 | 5 | mettime, Fernmetastasen, CD44Int01 |
| uv_oro_hpvpos_dm | univariable_cox | 60 | 55 | 5 | mettime, Fernmetastasen, CD44Int01 |
| uv_oro_os | univariable_cox | 126 | 113 | 13 | todtime, Tod, CD44Int01 |
| uv_oro_hpvneg_os | univariable_cox | 63 | 58 | 5 | todtime, Tod, CD44Int01 |
| uv_oro_hpvpos_os | univariable_cox | 60 | 55 | 5 | todtime, Tod, CD44Int01 |
| mv_all_lrc | multivariable_cox | 221 | 195 | 26 | lrrtime, LRRK, CD44Int01, HPV16, ECEStatus, Mundhöhle, Oropharynx |
| mv_all_dm | multivariable_cox | 221 | 195 | 26 | mettime, Fernmetastasen, CD44Int01, HPV16, ECEStatus, Mundhöhle, Oropharynx |
| mv_all_os | multivariable_cox | 221 | 195 | 26 | todtime, Tod, CD44Int01, HPV16, ECEStatus, Mundhöhle, Oropharynx |
| mv_hpvneg_lrc | multivariable_cox | 143 | 130 | 13 | lrrtime, LRRK, CD44Int01, ECEStatus, Mundhöhle, Oropharynx |
| mv_hpvneg_dm | multivariable_cox | 143 | 130 | 13 | mettime, Fernmetastasen, CD44Int01, ECEStatus, Mundhöhle, Oropharynx |
| mv_hpvneg_os | multivariable_cox | 143 | 130 | 13 | todtime, Tod, CD44Int01, ECEStatus, Mundhöhle, Oropharynx |

## 2. Reproduzierte Kreuztabellen und Praediktionskennwerte

### CD44Int01 × HPV16

- Status: `match`
- Quelle: figure: context/04_Ergenissse_CD44_Auswertungen_IHC_für_Martin/CD44_image19.png

| CD44Int01 \ HPV16 | HPV16 = 0 | HPV16 = 1 |
| --- | ---: | ---: |
| CD44 neg | 14 | 30 |
| CD44 pos | 116 | 35 |

- Assoziationstest: `chi_square`, p = 0.000, min. erwartete Zellhaeufigkeit = 14.667

### CD44Int01 × p16 (proxy for p53-labelled figure)

- Status: `not_verifiable` - The source figure reports p53, but the current CSV only contains p16. The audit therefore reports p16 counts and marks the comparison as not directly verifiable.
- Quelle: figure: context/04_Ergenissse_CD44_Auswertungen_IHC_für_Martin/CD44_image19.png (Figure label says p53; audit uses p16 by project decision.)

| CD44Int01 \ p16 | p16 = 0 | p16 = 1 |
| --- | ---: | ---: |
| CD44 neg | 13 | 29 |
| CD44 pos | 104 | 45 |

- Assoziationstest: `chi_square`, p = 0.000, min. erwartete Zellhaeufigkeit = 16.272

### CD44Int01 × LRRK

- Status: `match`
- Quelle: figure: context/04_Ergenissse_CD44_Auswertungen_IHC_für_Martin/CD44_image20.png

| CD44Int01 \ LRRK | LRRK = 0 | LRRK = 1 |
| --- | ---: | ---: |
| CD44 neg | 43 | 1 |
| CD44 pos | 123 | 28 |

- Assoziationstest: `chi_square`, p = 0.008, min. erwartete Zellhaeufigkeit = 6.544
- Praediktionskennwerte: Sensitivitaet 0.966, Spezifitaet 0.259, PPV 0.185, NPV 0.977.

## 3. Reproduzierte Log-Rank-p-Werte

| Check | Label | N | Ereignisse | p (berechnet) | p (erwartet) | Status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| lr_all_lrc | Alle Patienten · LRC | 195 | 29 | 0.008 | 0.008 | tolerance_match |
| lr_hpvneg_lrc | HPV16-negativ · LRC | 130 | 27 | 0.053 | 0.053 | tolerance_match |
| lr_hpvpos_lrc | HPV16-positiv · LRC | 65 | 2 | 0.952 | 0.952 | tolerance_match |
| lr_all_dm | Alle Patienten · DM | 195 | 39 | 0.075 | 0.075 | tolerance_match |
| lr_hpvneg_dm | HPV16-negativ · DM | 130 | 33 | 0.269 | 0.269 | tolerance_match |
| lr_hpvpos_dm | HPV16-positiv · DM | 65 | 6 | 0.818 | 0.818 | tolerance_match |
| lr_all_os | Alle Patienten · OS | 195 | 66 | 0.089 | 0.089 | tolerance_match |
| lr_hpvneg_os | HPV16-negativ · OS | 130 | 56 | 0.423 | 0.423 | tolerance_match |
| lr_hpvpos_os | HPV16-positiv · OS | 65 | 10 | 0.615 | 0.615 | tolerance_match |
| lr_oro_lrc | Oropharynx · LRC | 113 | 11 | 0.090 | 0.009 | mismatch |
| lr_oro_hpvneg_lrc | Oropharynx + HPV16-negativ · LRC | 58 | 10 | 0.157 | 0.157 | tolerance_match |
| lr_oro_hpvpos_lrc | Oropharynx + HPV16-positiv · LRC | 55 | 1 | 0.317 | 0.317 | tolerance_match |
| lr_oro_dm | Oropharynx · DM | 113 | 13 | 0.417 | 0.417 | tolerance_match |
| lr_oro_hpvneg_dm | Oropharynx + HPV16-negativ · DM | 58 | 10 | 0.545 | 0.545 | tolerance_match |
| lr_oro_hpvpos_dm | Oropharynx + HPV16-positiv · DM | 55 | 3 | 0.464 | 0.464 | tolerance_match |
| lr_oro_os | Oropharynx · OS | 113 | 32 | 0.225 | 0.225 | tolerance_match |
| lr_oro_hpvneg_os | Oropharynx + HPV16-negativ · OS | 58 | 24 | 0.361 | 0.361 | tolerance_match |
| lr_oro_hpvpos_os | Oropharynx + HPV16-positiv · OS | 55 | 8 | 0.689 | 0.689 | tolerance_match |

## 4. Reproduzierte univariable Cox-Modelle

Hinweis: Fuer Tabelle 5-8 bewertet der Audit-Status primär HR und 95%-KI. Die p-Werte werden im Log-Rank-Abschnitt separat gegen die Abbildungen und den Ergebnisteil geprueft.

| Check | Label | N | Ereignisse | HR | 95%-KI | p | Status |
| --- | --- | ---: | ---: | ---: | --- | ---: | --- |
| uv_all_lrc | Alle Patienten · LRC | 195 | 29 | 9.086 | 1.235 - 66.821 | 0.030 | tolerance_match |
| uv_hpvneg_lrc | HPV16-negativ · LRC | 130 | 27 | 26842897.811 | 0.000 - inf | 0.995 | mismatch |
| uv_all_dm | Alle Patienten · DM | 195 | 39 | 2.292 | 0.896 - 5.862 | 0.084 | tolerance_match |
| uv_hpvneg_dm | HPV16-negativ · DM | 130 | 33 | 2.196 | 0.525 - 9.181 | 0.281 | mismatch |
| uv_all_os | Alle Patienten · OS | 195 | 66 | 1.781 | 0.908 - 3.495 | 0.093 | tolerance_match |
| uv_hpvneg_os | HPV16-negativ · OS | 130 | 56 | 1.451 | 0.579 - 3.638 | 0.427 | mismatch |
| uv_hpvpos_lrc | HPV16-positiv · LRC | 65 | 2 | 0.918 | 0.057 - 14.683 | 0.952 | not_verifiable |
| uv_hpvpos_dm | HPV16-positiv · DM | 65 | 6 | 0.829 | 0.167 - 4.116 | 0.818 | not_verifiable |
| uv_hpvpos_os | HPV16-positiv · OS | 65 | 10 | 0.726 | 0.207 - 2.545 | 0.617 | not_verifiable |
| uv_oro_lrc | Oropharynx · LRC | 113 | 11 | 4.958 | 0.634 - 38.777 | 0.127 | not_verifiable |
| uv_oro_hpvneg_lrc | Oropharynx + HPV16-negativ · LRC | 58 | 10 | 10780956.624 | 0.000 - inf | 0.994 | not_verifiable |
| uv_oro_hpvpos_lrc | Oropharynx + HPV16-positiv · LRC | 55 | 1 | 0.000 | 0.000 - inf | 0.996 | not_verifiable |
| uv_oro_dm | Oropharynx · DM | 113 | 13 | 1.698 | 0.467 - 6.179 | 0.422 | not_verifiable |
| uv_oro_hpvneg_dm | Oropharynx + HPV16-negativ · DM | 58 | 10 | 1.875 | 0.237 - 14.836 | 0.552 | not_verifiable |
| uv_oro_hpvpos_dm | Oropharynx + HPV16-positiv · DM | 55 | 3 | 0.418 | 0.038 - 4.635 | 0.478 | not_verifiable |
| uv_oro_os | Oropharynx · OS | 113 | 32 | 1.674 | 0.722 - 3.880 | 0.230 | not_verifiable |
| uv_oro_hpvneg_os | Oropharynx + HPV16-negativ · OS | 58 | 24 | 1.763 | 0.514 - 6.040 | 0.367 | not_verifiable |
| uv_oro_hpvpos_os | Oropharynx + HPV16-positiv · OS | 55 | 8 | 0.752 | 0.184 - 3.062 | 0.690 | not_verifiable |

## 5. Multivariable Cox-Audits inkl. PH-Diagnostik-Status

### Alle Patienten · multivariables Cox-Modell fuer LRC

- Status: `mismatch` - Mundhöhle.hr: actual 2.907 vs expected 2.110.
- Complete-Case-N: 195
- Ereignisse: 29
- PH-Diagnostik: `ok`

| Kovariate | HR | 95%-KI | p |
| --- | ---: | --- | ---: |
| CD44+ | 4.374 | 0.572 - 33.464 | 0.155 |
| HPV16 DNA+ | 0.204 | 0.046 - 0.913 | 0.038 |
| ECE-Status | 1.564 | 0.723 - 3.383 | 0.256 |
| Mundhoehlen CA | 2.907 | 0.816 - 10.360 | 0.100 |
| Oropharynx CA | 1.380 | 0.376 - 5.065 | 0.628 |

### Alle Patienten · multivariables Cox-Modell fuer DM

- Status: `mismatch` - Mundhöhle.hr: actual 0.611 vs expected 2.120.
- Complete-Case-N: 195
- Ereignisse: 39
- PH-Diagnostik: `potential_violation` (auffaellige Kovariaten: Oropharynx)

| Kovariate | HR | 95%-KI | p |
| --- | ---: | --- | ---: |
| CD44+ | 1.677 | 0.607 - 4.631 | 0.318 |
| HPV16 DNA+ | 0.493 | 0.184 - 1.315 | 0.158 |
| ECE-Status | 3.156 | 1.502 - 6.635 | 0.002 |
| Mundhoehlen CA | 0.611 | 0.266 - 1.400 | 0.244 |
| Oropharynx CA | 0.288 | 0.120 - 0.692 | 0.005 |

### Alle Patienten · multivariables Cox-Modell fuer OS

- Status: `mismatch` - Mundhöhle.hr: actual 2.281 vs expected 1.680.
- Complete-Case-N: 195
- Ereignisse: 66
- PH-Diagnostik: `ok`

| Kovariate | HR | 95%-KI | p |
| --- | ---: | --- | ---: |
| CD44+ | 1.063 | 0.515 - 2.195 | 0.869 |
| HPV16 DNA+ | 0.320 | 0.153 - 0.670 | 0.003 |
| ECE-Status | 1.712 | 1.027 - 2.853 | 0.039 |
| Mundhoehlen CA | 2.281 | 1.011 - 5.146 | 0.047 |
| Oropharynx CA | 1.360 | 0.613 - 3.018 | 0.450 |

### HPV16-negativ · multivariables Cox-Modell fuer LRC

- Status: `match` - The manuscript states that the HPV16-negative LRC Cox model could not be estimated because no event occurred in the CD44-negative group.
- Complete-Case-N: 130
- Ereignisse: 27
- Grund: Covariate CD44Int01 has zero events in level(s) 0; model is structurally not identifiable.

### HPV16-negativ · multivariables Cox-Modell fuer DM

- Status: `mismatch` - CD44Int01.hr: actual 2.430 vs expected 1.640.
- Complete-Case-N: 130
- Ereignisse: 33
- PH-Diagnostik: `ok`

| Kovariate | HR | 95%-KI | p |
| --- | ---: | --- | ---: |
| CD44+ | 2.430 | 0.568 - 10.385 | 0.231 |
| ECE-Status | 3.094 | 1.404 - 6.819 | 0.005 |
| Mundhoehlen CA | 0.574 | 0.240 - 1.371 | 0.211 |
| Oropharynx CA | 0.352 | 0.142 - 0.875 | 0.025 |

### HPV16-negativ · multivariables Cox-Modell fuer OS

- Status: `mismatch` - CD44Int01.ci_high: actual 3.303 vs expected 2.190.
- Complete-Case-N: 130
- Ereignisse: 56
- PH-Diagnostik: `ok`

| Kovariate | HR | 95%-KI | p |
| --- | ---: | --- | ---: |
| CD44+ | 1.295 | 0.508 - 3.303 | 0.588 |
| ECE-Status | 1.859 | 1.065 - 3.244 | 0.029 |
| Mundhoehlen CA | 2.399 | 1.016 - 5.669 | 0.046 |
| Oropharynx CA | 1.545 | 0.661 - 3.615 | 0.315 |

## 6. Diskrepanzenliste

| Check | Kategorie | Status | Kurzbeschreibung |
| --- | --- | --- | --- |
| ct_cd44_p16_proxy_for_p53 | crosstabs | not_verifiable | The source figure reports p53, but the current CSV only contains p16. The audit therefore reports p16 counts and marks the comparison as not directly verifiable. |
| lr_oro_lrc | logrank | mismatch | p_value: actual 0.090 vs expected 0.009. |
| uv_hpvneg_lrc | univariable_cox | mismatch | hr: actual 26842897.811 vs expected 5.210. |
| uv_hpvneg_dm | univariable_cox | mismatch | hr: actual 2.196 vs expected 1.490. |
| uv_hpvneg_os | univariable_cox | mismatch | hr: actual 1.451 vs expected 1.160. |
| uv_hpvpos_lrc | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| uv_hpvpos_dm | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| uv_hpvpos_os | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| uv_oro_lrc | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| uv_oro_hpvneg_lrc | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| uv_oro_hpvpos_lrc | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| uv_oro_dm | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| uv_oro_hpvneg_dm | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| uv_oro_hpvpos_dm | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| uv_oro_os | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| uv_oro_hpvneg_os | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| uv_oro_hpvpos_os | univariable_cox | not_verifiable | No expected manuscript or figure value stored in the spec for this check. |
| mv_all_lrc | multivariable_cox | mismatch | Mundhöhle.hr: actual 2.907 vs expected 2.110. |
| mv_all_dm | multivariable_cox | mismatch | Mundhöhle.hr: actual 0.611 vs expected 2.120. |
| mv_all_os | multivariable_cox | mismatch | Mundhöhle.hr: actual 2.281 vs expected 1.680. |
| mv_hpvneg_dm | multivariable_cox | mismatch | CD44Int01.hr: actual 2.430 vs expected 1.640. |
| mv_hpvneg_os | multivariable_cox | mismatch | CD44Int01.ci_high: actual 3.303 vs expected 2.190. |

## Referenzen

- Altman DG, McShane LM, Sauerbrei W, Taube SE. Reporting recommendations for tumor marker prognostic studies (REMARK): explanation and elaboration. BMC Medicine. 2012;10(1):51. https://doi.org/10.1186/1741-7015-10-51
- Grambsch PM, Therneau TM. Proportional hazards tests and diagnostics based on weighted residuals. Biometrika. 1994;81(3):515-526. https://doi.org/10.1093/biomet/81.3.515
