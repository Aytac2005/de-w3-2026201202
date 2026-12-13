\# Həftə 3: Ulduz sxemi və analitik SQL



\*\*Ad, soyad:\*\* Aytac Isayeva | \*\*Tələbə ID:\*\* 2026201202 | \*\*Qrup:\*\* M656a



\## 1. Domen təhlili



\*\*Domen:\*\* fitnes (üzv, məşq, ziyarət). Filiallar: Binəqədi, Nəsimi, Xətai.



Fitnes klubun üzvləri (standart və ya premium plan) üç filialda müxtəlif məşqlərə ziyarət edir. Hər ziyarət bir üzvü, bir məşq növünü, bir filialı və bir günü birləşdirir, miqdar və gəlir ilə. Üzvlər zamanla filial və plan dəyişə bilir, ona görə üzv ölçüsü tarixçə ilə (SCD tip 2) saxlanılır. Məqsəd filial, ay və məşq üzrə gəlir və fəallığı analiz etməkdir.



\*\*Dənəvərlik:\*\* Fakt cədvəlinin bir sətri = bir üzvün bir filialda, bir gündə bir məşqə etdiyi bir ziyarətdir (miqdar ilə).



\## 2. Sxem



Əl ilə çəkilmiş ulduz sxemi: `schema\_hand.jpg`. Mərkəzdə `fact\_event`, ətrafında 4 ölçü: `dim\_date`, `dim\_branch`, `dim\_item`, `dim\_person`. DDL: `schema.sql` (birinci və xarici açarlar, NOT NULL, CHECK məhdudiyyətləri).



Qeyd: cədvəllərin adları ümumi şablona uyğun saxlanılıb: `dim\_person` = üzv, `dim\_item` = məşq, `fact\_event` = ziyarət.



\## 3. Yükləmə



Python + SQLAlchemy + DuckDB (`load.py`). `dim\_date` data aralığına görə (2026-01-01 ... 2026-12-31) bir `INSERT ... SELECT` ilə `range()` funksiyası ilə doldurulub.



| Cədvəl | Sətir sayı |

|---|---|

| dim\_date | 365 |

| dim\_branch | 3 |

| dim\_item | 300 |

| dim\_person | 842 |

| fact\_event | 25000 |



`dim\_person` = 800 üzv + 42 köhnə versiya. Fakt cədvəlində heç bir sətir itməyib (25000 = mənbə sətir sayı).



\## 4. SCD tip 2



`changes` faylındakı 42 dəyişiklik `dim\_person`-a tətbiq edilib. Hər dəyişiklik köhnə versiyanı bağlayır (`valid\_to`, `is\_current = False`) və yeni versiya açır (`valid\_to = 9999-12-31`, `is\_current = True`). Fakt sətri ziyarət tarixinə uyğun versiyaya bağlanır: `event\_date >= valid\_from AND event\_date < valid\_to`.



Ən çox dəyişiklik olan şəxs: bütün 42 dəyişiklik fərqli üzvlərə aiddir, yəni hər dəyişən üzvün 2 versiyası var və bərabərlik yaranır. Sorğu bərabərlikdə ən kiçik `person\_id`-ni seçir (`ORDER BY COUNT(\*) DESC, person\_id`).



| person\_key | person\_id | filial | plan | valid\_from | valid\_to | is\_current |

|---|---|---|---|---|---|---|

| 31 | 31 | Xətai | standart | 2026-01-01 | 2026-10-01 | False |

| 32 | 31 | Nəsimi | premium | 2026-10-01 | 9999-12-31 | True |



\## 5. Analitik sorğular



Hər sorğu `queries/` qovluğunda ayrıca faylda, ayrıca commit ilə.



\### 5a. Filial üzrə aylıq ziyarət sayı və gəlir (CTE)

Nəticə 33 sətirdir (3 filial x 11 ay). İlk sətirlər (Binəqədi):



| Ay | Ziyarət | Gəlir |

|---|---|---|

| 1 | 770 | 40859.02 |

| 2 | 711 | 36833.42 |

| 3 | 739 | 39549.74 |

| 4 | 699 | 38580.46 |

| 5 | 774 | 43142.06 |



\### 5b. Hər ayın top-3 məşqi (DENSE\_RANK)

Nəticə 33 sətirdir (11 ay x 3). İlk sətirlər:



| Ay | Məşq | Gəlir | Yer |

|---|---|---|---|

| 1 | məşq\_275 | 1324.60 | 1 |

| 1 | məşq\_172 | 1227.80 | 2 |

| 1 | məşq\_13 | 1194.24 | 3 |

| 2 | məşq\_225 | 1389.60 | 1 |

| 2 | məşq\_220 | 1385.89 | 2 |



\*\*Seçim: `DENSE\_RANK`.\*\* Gəlirlər bərabər olarsa, `DENSE\_RANK` yerləri atlamır (1, 2, 2, 3), `RANK` isə 1, 2, 2, 4 verərdi və "top-3" bir məşqi itirərdi. Bu datada bərabərlik olmayıb (hər ay tam 3 sətir), amma düzgün seçim təhlükəsizdir.



\### 5c. Filial üzrə aylıq artım faizi (LAG)

Hər filialın ilk ayında əvvəlki ay olmadığı üçün `prev\_rev` və `growth\_pct` boşdur (NULL). İlk sətirlər (Binəqədi):



| Ay | Gəlir | Əvvəlki ay | Artım % |

|---|---|---|---|

| 1 | 40859.02 | NULL | NULL |

| 2 | 36833.42 | 40859.02 | -9.85 |

| 3 | 39549.74 | 36833.42 | 7.37 |

| 4 | 38580.46 | 39549.74 | -2.45 |

| 5 | 43142.06 | 38580.46 | 11.82 |



\### 5d. Heç vaxt istifadə olunmamış məşqlər (anti-join)

Nəticə: \*\*0 sətir\*\*. Bu gözləniləndir: 25000 ziyarət 300 məşq arasında paylanıb və hər məşq ən azı bir

