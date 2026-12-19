# Facts Pack

## 1. RQ1 city test, RQ2 city count, and unmatched rows

### Reconciliation

The RQ1 city-versus-period chi-square is based on 17,183 rows and 13 city categories, despite the 187 unmatched traffic rows. The test does not exclude all unmatched rows: it removes cities with fewer than five time-valid rows, not rows based on LGU matching.

The code at `src/analysis.py:126-129` computes:

```python
active_cities = valid_time["City"].value_counts()
keep_cities = active_cities[active_cities >= 5].index
sub_city = valid_time[valid_time["City"].isin(keep_cities)]
```

The resulting table is `outputs/tables/rq1_chi2_tests.csv`:

```csv
test,chi2,p_value,dof,n_rows,dropped_missing_time_rows
day_type_vs_period_type,16.31241329088352,5.371095244913443e-05,1,17190,122
city_vs_period_type,30.738694007970402,0.002158972546809584,12,17183,122
```

The 17,190 time-valid rows first pass the RQ1 table; 17,183 remain in the city test. Therefore 7 time-valid rows are dropped by the frequency threshold, not because their cities are unmatched. A focused read of the existing integrated traffic data reproduces the exclusion:

- Malabon: 4 valid-time rows
- Navotas: 3 valid-time rows
- Combined dropped: 7 rows

This result follows `src/analysis.py:126-129`; Malabon and Navotas counts also appear in `outputs/tables/rq1_city_time_day_summary.csv` and RQ3 city tables.

The city test has dof 12 because the contingency table has 13 retained city categories (including `Unknown`) and 2 period categories:

`(13 - 1) * (2 - 1) = 12`

This is reported by `outputs/tables/rq1_chi2_tests.csv`.

RQ2 uses 14 cities because `src/analysis.py:153-177` filters to rows with `LGU_Matched` and nonmissing population/density, then groups by `City`. This is not the same population of cities used by RQ1:

- RQ2 explicitly excludes the 187 `Unknown` city rows through the `LGU_Matched` filter (`src/analysis.py:153`).
- RQ2 excludes Las Piñas, Muntinlupa, and Pateros because they have no traffic records (`src/analysis.py:153`, `README.md:162-166`).
- RQ2 retains 14 named LGUs with matched records.

The RQ2 city count is reported by `outputs/tables/rq2_correlation_summary.csv`: `n_cities=14` for all four metrics.

## 2. LGU rows and unmatched LGUs

`data/processed/lgu_final.csv` contains 17 data rows:

1. Caloocan
2. Las Piñas
3. Makati
4. Malabon
5. Mandaluyong
6. Manila
7. Marikina
8. Muntinlupa
9. Navotas
10. Parañaque
11. Pasay
12. Pasig
13. Pateros
14. Quezon City
15. San Juan
16. Taguig
17. Valenzuela

The list and populations are recorded in `data/processed/lgu_final.csv:2-18`.

The LGU table is not 18 LGUs in `lgu_final.csv`: that file has 17 data rows. The README describes the raw LGU file as 18 rows including the aggregate `Total` at `README.md:158-166`; `src/cleaning.py:59-65` removes the row where `City or municipality == "Total"`.

The LGUs present in `lgu_final.csv` but absent from the traffic-city set are:

- Las Piñas
- Muntinlupa
- Pateros

That absence is stated in `src/analysis.py:153` as “Las Piñas, Muntinlupa, Pateros have 0 records” and is consistent with the integration merge logic in `src/integration.py:69-95`.

The traffic side contains `Unknown` as a nonmatching city. `data/processed/traffic_final.csv` has 187 rows with `City == "Unknown"` after preprocessing: `src/preprocess.py:68-75` fills missing city labels with `Unknown`, and `src/integration.py:78-94` compares traffic cities against LGU cities.

The exact no-match set therefore is:

- LGUs without traffic: Las Piñas, Muntinlupa, Pateros
- Traffic city with no LGU match: `Unknown`

There is no duplicate city in `lgu_final.csv`: `src/integration.py:86` validates the LGU key as many-to-one, and `src/integration.py:65` logs duplicate city counts. The aggregate `Total` row is removed before `lgu_final.csv` is written by `src/cleaning.py:59-65`.

## 3. Population implied by RQ2 rates

The formula is incidents divided by incidents-per-100,000 multiplied by 100,000:

`implied population = incidents / incidents_per_100k * 100000`

### Makati

From `outputs/tables/rq2_city_density_rates.csv`:

- Incidents: 2,431
- Population column: 309,770
- Reported incidents-per-100k: 784.7758014010395

Back-calculation:

`2431 / 784.7758014010395 * 100000 = 309769.99999999994`

This is effectively the exact population value 309,770 and is consistent with `data/processed/lgu_final.csv:4`.

### Mandaluyong

From `outputs/tables/rq2_city_density_rates.csv`:

- Incidents: 2,978
- Population column: 465,902
- Reported incidents-per-100k: 639.1902159681649

Back-calculation:

`2978 / 639.1902159681649 * 100000 = 465902.00000000006`

This is effectively the exact population value 465,902 and is consistent with `data/processed/lgu_final.csv:6`.

No inconsistency is found for Makati or Mandaluyong. The back-calculated values differ from the LGU population columns only by floating-point rounding.

## 4. Observed-date coverage and missing-date exposure

The README states 2018–2020 coverage at `README.md:70`.

The 2018–2020 calendar has:

- 2018: 365 days
- 2019: 365 days
- 2020: 366 days
- Total: 1,096 calendar days

RQ1 records 522 observed weekday dates and 193 observed weekend dates. `src/visualization.py:118-119` now derives these counts from the data and checks that both day types exist, instead of comparing them with fixed numbers, and the figure footnotes print the derived counts.

`522 + 193 = 715 observed dates`.

The gap is:

`1096 - 715 = 381 calendar days`

The gap represents 34.76277372262774 percent of the 1,096-day stated coverage:

`381 / 1096 * 100 = 34.76277372262774`

It should not be assumed that these 381 days are all absent from the source; the RQ1 code counts only dates that occur among rows remaining after dropping missing/unusable time. `src/analysis.py:58-69` removes unusable time/date rows before computing unique dates.

Missing dates are not assigned synthetic exposure. `src/analysis.py:58-69` defines `n_weekday_days` and `n_weekend_days` from distinct dates in the valid-time subset. `src/analysis.py:71-82` uses those observed counts as `window_days` and multiplies by 18 exposure hours for off-peak or 6 exposure hours for rush hour:

- Weekday exposure: 522 observed weekdays
- Weekend exposure: 193 observed weekend dates
- Off-peak hours per observed date: 18
- Rush-hour hours per observed date: 6

The resulting exposure totals are therefore:

- Weekday off-peak: `522 * 18 = 9396`
- Weekday rush: `522 * 6 = 3132`
- Weekend off-peak: `193 * 18 = 3474`
- Weekend rush: `193 * 6 = 1158`

These values appear in `outputs/tables/rq1_city_time_day_summary.csv` and are summed in `src/analysis.py:71-82`.

## 5. RQ1 rush versus off-peak rates and effect sizes

### Rush-hour window

The exact code at `src/analysis.py:9-19` and `src/analysis.py:38-55` defines:

- Rush window: 06:00:00 through 09:00:00
- Rush window: 16:00:00 through 19:00:00
- Morning: 06:00, 07:00, and 08:00 plus exact 09:00:00
- Evening: 16:00, 17:00, and 18:00 plus exact 19:00:00
- Rush: 6 exposure hours per day
- Off-peak: 18 exposure hours per day

### Aggregate rates

Aggregate sums calculated from `outputs/tables/rq1_city_time_day_summary.csv`:

| Day type | Period | Incidents | Window hours | Incidents per exposure hour |
|---|---|---:|---:|---:|
| Weekday | Off-Peak | 8,542 | 140,940 | 0.060607 |
| Weekday | Rush Hour | 5,185 | 46,980 | 0.110366 |
| Weekend | Off-Peak | 2,284 | 45,162 | 0.050573 |
| Weekend | Rush Hour | 1,179 | 13,896 | 0.084845 |

The underlying row-level incident counts and window hours are in `outputs/tables/rq1_city_time_day_summary.csv`.

### RQ1 chi-square effect sizes

Day type versus period:

- Chi-square: 16.31241329088352
- p-value: 0.00005371095244913443
- dof: 1
- n: 17,190
- Phi/Cramer's V for a 2-by-2 table: `sqrt(16.31241329088352 / 17190) = 0.030804996922914926`

Source: `outputs/tables/rq1_chi2_tests.csv`.

City versus period:

- Chi-square: 30.738694007970402
- p-value: 0.002158972546809584
- dof: 12
- n: 17,183
- Cramer's V: `sqrt(30.738694007970402 / (17183 * 1)) = 0.04229540723115633`

The city-versus-period minimum dimension is 1 because the table has 13 city categories and 2 period categories. Source: `outputs/tables/rq1_chi2_tests.csv` and `src/analysis.py:126-133`.

## 6. RQ3: incident and vehicle counts

The RQ3 vehicle table counts exploded vehicle mentions, not unique incidents. `src/analysis.py:250-254` applies `extract_vehicle_categories()` to `Involved`, then:

```python
exploded = work.explode("vehicle_categories", ignore_index=True)
veh_ct = pd.crosstab(exploded["vehicle_categories"], exploded["incident_category"])
```

The statistical test uses `n_obs = ct_sc.to_numpy().sum()` at `src/analysis.py:260-262`. The resulting n is 26,976 in `outputs/tables/rq3_stall_vs_collision_chi2.csv`.

The overall incident categories are in `outputs/tables/rq3_overall_proportions.csv`:

- Active Collision: 12,787 incidents
- Stall / Mechanical Failure: 3,964 incidents
- Other / Non-Collision: 561 incidents
- Total: 17,312 incidents

The RQ3 vehicle/incident cross-tab is in `outputs/tables/rq3_vehicle_by_category_crosstab.csv`.

### Incident keyword rules

At `src/analysis.py:202-212`:

1. Convert `Type` to uppercase.
2. If it contains `STALL`, classify as `Stall / Mechanical Failure`.
3. Else if it contains `ACCIDENT`, `COLLISION`, `HIT AND RUN`, or `HIT & RUN`, classify as `Active Collision`.
4. Otherwise classify as `Other / Non-Collision`.

### Vehicle keyword rules

At `src/analysis.py:215-239`:

1. `Unknown`, blank, `NAN`, or `NONE` becomes `Unknown`.
2. Motorcycle when the value contains `MC` or `MOTORCYCLE`.
3. Public Utility / Bus / Jeep for `BUS`, `PUJ`, `JEEP`, `UV`, `FX`, `COASTER`, `MINIBUS`, or `MINI BUS`.
4. Truck / Heavy & Cargo for `TRUCK`, `TRAILER`, `WING VAN`, `WINGVAN`, `CLOSED VAN`, `CLOSE VAN`, `DELIVERY VAN`, `ELF`, `DUMP`, `TANKER`, `MIXER`, `TOW`, `CRANE`, or `ARMORED`.
5. Private Car / SUV / AUV / Van / Taxi for `CAR`, `SUV`, `AUV`, `VAN`, `TAXI`, `PICK UP`, `PICK-UP`, `L300`, `INNOVA`, `FORTUNER`, `PAJERO`, `REVO`, `URVAN`, `STAREX`, `ADVENTURE`, or `MULTICAB`.
6. If no keyword matches, classify as `Other Vehicle`.

Each incident can receive multiple vehicle-category labels, because the code appends every matching category and later explodes the list. For example, a record containing `CAR AND TRUCK` can appear in both Private Car and Truck categories.

## 7. Verbatim RQ1-RQ3 from README

The exact analytical questions are at `README.md:20-23`:

> 1. How do temporal peak windows (rush hour vs. off-peak) and collision densities across Metro Manila cities shift between standard workdays (Monday–Friday) and weekends?

> 2. To what degree do differences in urban density explain variations in localized collision rates across Metro Manila LGUs, and which cities deviate most from this trend as high-risk anomalies?

> 3. What proportion of total recorded roadway disruptions in Metro Manila is attributable to vehicular stalls and mechanical failures compared to active collisions, and which specific vehicle categories are most susceptible to operational breakdowns?

## 8. Full contents of every `outputs/tables/*.csv`

### `outputs/tables/rq1_chi2_tests.csv`

```csv
test,chi2,p_value,dof,n_rows,dropped_missing_time_rows
day_type_vs_period_type,16.31241329088352,5.371095244913443e-05,1,17190,122
city_vs_period_type,30.738694007970402,0.002158972546809584,12,17183,122
```

### `outputs/tables/rq1_city_time_day_summary.csv`

```csv
City,day_type,period_type,incident_count,window_days,window_hours,avg_daily_incidents,incidents_per_hour,pct_of_city
Caloocan,Weekday,Off-Peak,37,522,9396.0,0.07088122605363985,0.0039378458918688805,52.85714285714286
Caloocan,Weekday,Rush Hour,17,522,3132.0,0.032567049808429116,0.005427841634738187,24.285714285714285
Caloocan,Weekend,Off-Peak,10,193,3474.0,0.05181347150259067,0.0028785261945883708,14.285714285714285
Caloocan,Weekend,Rush Hour,6,193,1158.0,0.031088082901554404,0.0051813471502590676,8.571428571428571
Makati,Weekday,Off-Peak,1264,522,9396.0,2.421455938697318,0.13452532992762878,52.231404958677686
Makati,Weekday,Rush Hour,718,522,3132.0,1.3754789272030652,0.22924648786717752,29.669421487603305
Makati,Weekend,Off-Peak,268,193,3474.0,1.38860103626943,0.07714450201496834,11.074380165289256
Makati,Weekend,Rush Hour,170,193,1158.0,0.8808290155440415,0.14680483592400692,7.024793388429752
Malabon,Weekday,Off-Peak,3,522,9396.0,0.005747126436781609,0.00031928480204342275,75.0
Malabon,Weekday,Rush Hour,1,522,3132.0,0.0019157088122605363,0.00031928480204342275,25.0
Mandaluyong,Weekday,Off-Peak,1483,522,9396.0,2.8409961685823757,0.15783312047679865,49.98314796090327
Mandaluyong,Weekday,Rush Hour,922,522,3132.0,1.7662835249042146,0.2943805874840358,31.07516009437142
Mandaluyong,Weekend,Off-Peak,375,193,3474.0,1.9430051813471503,0.1079447322970639,12.639029322548028
Mandaluyong,Weekend,Rush Hour,187,193,1158.0,0.9689119170984456,0.1614853195164076,6.302662622177284
Manila,Weekday,Off-Peak,149,522,9396.0,0.28544061302681994,0.015857811834823328,43.567251461988306
Manila,Weekday,Rush Hour,107,522,3132.0,0.2049808429118774,0.034163473818646234,31.28654970760234
Manila,Weekend,Off-Peak,45,193,3474.0,0.23316062176165803,0.012953367875647668,13.157894736842104
Manila,Weekend,Rush Hour,41,193,1158.0,0.21243523316062177,0.03540587219343696,11.988304093567251
Marikina,Weekday,Off-Peak,47,522,9396.0,0.09003831417624521,0.0050021285653469565,40.17094017094017
Marikina,Weekday,Rush Hour,42,522,3132.0,0.08045977011494253,0.013409961685823755,35.8974358974359
Marikina,Weekend,Off-Peak,19,193,3474.0,0.09844559585492228,0.005469199769717904,16.23931623931624
Marikina,Weekend,Rush Hour,9,193,1158.0,0.046632124352331605,0.007772020725388601,7.6923076923076925
Navotas,Weekday,Off-Peak,1,522,9396.0,0.0019157088122605363,0.00010642826734780758,33.33333333333333
Navotas,Weekday,Rush Hour,2,522,3132.0,0.0038314176245210726,0.0006385696040868455,66.66666666666666
ParaÃ±aque,Weekday,Off-Peak,38,522,9396.0,0.07279693486590039,0.004044274159216688,35.51401869158878
ParaÃ±aque,Weekday,Rush Hour,39,522,3132.0,0.07471264367816093,0.012452107279693486,36.44859813084112
ParaÃ±aque,Weekend,Off-Peak,14,193,3474.0,0.07253886010362694,0.004029936672423719,13.084112149532709
ParaÃ±aque,Weekend,Rush Hour,16,193,1158.0,0.08290155440414508,0.013816925734024179,14.953271028037381
Pasay,Weekday,Off-Peak,201,522,9396.0,0.3850574712643678,0.021392081736909322,45.9954233409611
Pasay,Weekday,Rush Hour,138,522,3132.0,0.26436781609195403,0.044061302681992334,31.57894736842105
Pasay,Weekend,Off-Peak,71,193,3474.0,0.36787564766839376,0.020437535981577434,16.247139588100687
Pasay,Weekend,Rush Hour,27,193,1158.0,0.13989637305699482,0.023316062176165803,6.178489702517163
Pasig,Weekday,Off-Peak,843,522,9396.0,1.6149425287356323,0.08971902937420179,49.15451895043732
Pasig,Weekday,Rush Hour,559,522,3132.0,1.0708812260536398,0.1784802043422733,32.59475218658892
Pasig,Weekend,Off-Peak,203,193,3474.0,1.0518134715025906,0.058434081750143925,11.83673469387755
Pasig,Weekend,Rush Hour,110,193,1158.0,0.5699481865284974,0.09499136442141623,6.41399416909621
Quezon City,Weekday,Off-Peak,4290,522,9396.0,8.218390804597702,0.4565772669220945,49.53238656044336
Quezon City,Weekday,Rush Hour,2544,522,3132.0,4.873563218390805,0.8122605363984674,29.373051610668515
Quezon City,Weekend,Off-Peak,1228,193,3474.0,6.362694300518135,0.3534830166954519,14.178501327791249
Quezon City,Weekend,Rush Hour,599,193,1158.0,3.1036269430051813,0.5172711571675302,6.916060501096871
San Juan,Weekday,Off-Peak,57,522,9396.0,0.10919540229885058,0.006066411238825032,47.107438016528924
San Juan,Weekday,Rush Hour,38,522,3132.0,0.07279693486590039,0.012132822477650063,31.40495867768595
San Juan,Weekend,Off-Peak,18,193,3474.0,0.09326424870466321,0.0051813471502590676,14.87603305785124
San Juan,Weekend,Rush Hour,8,193,1158.0,0.04145077720207254,0.0069084628670120895,6.6115702479338845
Taguig,Weekday,Off-Peak,21,522,9396.0,0.040229885057471264,0.002234993614303959,58.333333333333336
Taguig,Weekday,Rush Hour,9,522,3132.0,0.017241379310344827,0.0028735632183908046,25.0
Taguig,Weekend,Off-Peak,5,193,3474.0,0.025906735751295335,0.0014392630972941854,13.88888888888889
Taguig,Weekend,Rush Hour,1,193,1158.0,0.0051813471502590676,0.0008635578583765112,2.7777777777777777
Unknown,Weekday,Off-Peak,105,522,9396.0,0.20114942528735633,0.011174968071519796,56.75675675675676
Unknown,Weekday,Rush Hour,48,522,3132.0,0.09195402298850575,0.01532567049808429,25.945945945945947
Unknown,Weekend,Off-Peak,27,193,3474.0,0.13989637305699482,0.007772020725388601,14.594594594594595
Unknown,Weekend,Rush Hour,5,193,1158.0,0.025906735751295335,0.004317789291882556,2.7027027027027026
Valenzuela,Weekday,Off-Peak,3,522,9396.0,0.005747126436781609,0.00031928480204342275,60.0
Valenzuela,Weekday,Rush Hour,1,522,3132.0,0.0019157088122605363,0.00031928480204342275,20.0
Valenzuela,Weekend,Off-Peak,1,193,3474.0,0.0051813471502590676,0.0002878526194588371,20.0
```

### `outputs/tables/rq1_hourly_profile.csv`

```csv
day_type,hour,incident_count
Weekday,0.0,200
Weekday,1.0,87
Weekday,2.0,41
Weekday,3.0,50
Weekday,4.0,222
Weekday,5.0,512
Weekday,6.0,814
Weekday,7.0,1123
Weekday,8.0,1082
Weekday,9.0,1000
Weekday,10.0,912
Weekday,11.0,772
Weekday,12.0,677
Weekday,13.0,424
Weekday,14.0,651
Weekday,15.0,851
Weekday,16.0,823
Weekday,17.0,610
Weekday,18.0,691
Weekday,19.0,630
Weekday,20.0,546
Weekday,21.0,316
Weekday,22.0,360
Weekday,23.0,333
Weekend,0.0,47
Weekend,1.0,32
Weekend,2.0,16
Weekend,3.0,18
Weekend,4.0,68
Weekend,5.0,99
Weekend,6.0,201
Weekend,7.0,234
Weekend,8.0,192
Weekend,9.0,195
Weekend,10.0,240
Weekend,11.0,247
Weekend,12.0,218
Weekend,13.0,135
Weekend,14.0,214
Weekend,15.0,267
Weekend,16.0,214
Weekend,17.0,166
Weekend,18.0,167
Weekend,19.0,131
Weekend,20.0,129
Weekend,21.0,85
Weekend,22.0,69
Weekend,23.0,79
```

### `outputs/tables/rq2_city_density_rates.csv`

```csv
City,incidents,population_2024,area_km2,density_per_km2,incidents_per_100k_pop,incidents_per_km2,predicted_rate_per_100k,residual_rate_per_100k,residual_zscore,rate_zscore
Makati,2431,309770.0,18.17,17000.0,784.7758014010395,133.7919647771051,154.81096933285406,629.9648320681855,2.4946379549052113,2.4948806679853
Mandaluyong,2978,465902.0,11.26,41000.0,639.1902159681649,264.4760213143872,154.63929096818794,484.550924999977,1.9188041412104357,1.9183670342693993
Quezon City,8725,3084270.0,171.71,18000.0,282.8870364786481,50.8124162832683,154.80381606765962,128.08322041098847,0.5072049212251227,0.5074193769084954
Pasig,1723,853050.0,48.46,18000.0,201.98112654592347,35.55509698720594,154.80381606765962,47.17731047826385,0.18682044352070415,0.187034910371371
Pasay,445,453186.0,13.97,32000.0,98.19367765111896,31.853972798854688,154.70367035493774,-56.50999270381878,-0.22377752765586845,-0.22395961988063173
San Juan,121,134312.0,5.95,23000.0,90.08874858538329,20.33613445378151,154.76804974168752,-64.67930115630423,-0.2561276937183009,-0.25605484478084206
Marikina,119,471323.0,21.52,22000.0,25.2480782817728,5.529739776951673,154.77520300688195,-129.52712472510916,-0.5129227300961853,-0.5128215455373861
Manila,354,1902590.0,42.34,45000.0,18.60621573749468,8.360888049126121,154.61067790741026,-136.0044621699156,-0.538572752151375,-0.5391230801203467
ParaÃ±aque,111,703245.0,46.57,15000.0,15.78397286863042,2.383508696585785,154.8252758632429,-139.04130299461247,-0.5505985320023278,-0.550299059436705
Caloocan,70,1712945.0,55.8,31000.0,4.086529339821185,1.2544802867383513,154.71082362013215,-150.62429428031095,-0.5964667586424971,-0.596620511206322
Taguig,36,1308085.0,47.28,28000.0,2.752114732605297,0.7614213197969543,154.73228341571541,-151.98016868311012,-0.6018359722479658,-0.6019047446130993
Navotas,3,252878.0,8.94,28000.0,1.1863428214395875,0.33557046979865773,154.73228341571541,-153.54594059427583,-0.6080363723964866,-0.6081051445454994
Malabon,4,389929.0,15.71,25000.0,1.0258277789033388,0.2546148949713558,154.75374321129868,-153.72791543239535,-0.6087569861750689,-0.6087407782874216
Valenzuela,5,725173.0,47.02,15000.0,0.6894906456804101,0.10633772862611654,154.8252758632429,-154.13578521756247,-0.6103721357753991,-0.6100726611263125
```

### `outputs/tables/rq2_correlation_summary.csv`

```csv
metric,stat,p_value,n_cities
pearson_r_rate_vs_density,-0.0002640299782071462,0.9992852626810997,14
spearman_rho_rate_vs_density,0.01764066981571884,0.9522709140795195,14
ols_slope,-7.153265194420946e-06,0.9992852626810992,14
ols_intercept,154.9325748411592,,14
```

### `outputs/tables/rq3_by_city.csv`

```csv
City,incident_category,count,pct_within_city
Caloocan,Active Collision,52,74.28571428571429
Caloocan,Other / Non-Collision,6,8.571428571428571
Caloocan,Stall / Mechanical Failure,12,17.142857142857142
Makati,Active Collision,1753,72.11024269847799
Makati,Other / Non-Collision,72,2.9617441382147263
Makati,Stall / Mechanical Failure,606,24.92801316330728
Malabon,Active Collision,3,75.0
Malabon,Stall / Mechanical Failure,1,25.0
Mandaluyong,Active Collision,2113,70.95366017461383
Mandaluyong,Other / Non-Collision,79,2.6527871054398924
Mandaluyong,Stall / Mechanical Failure,786,26.39355271994627
Manila,Active Collision,241,68.07909604519774
Manila,Other / Non-Collision,48,13.559322033898304
Manila,Stall / Mechanical Failure,65,18.361581920903955
Marikina,Active Collision,83,69.74789915966386
Marikina,Other / Non-Collision,5,4.201680672268908
Marikina,Stall / Mechanical Failure,31,26.05042016806723
Navotas,Active Collision,2,66.66666666666666
Navotas,Stall / Mechanical Failure,1,33.33333333333333
ParaÃ±aque,Active Collision,85,76.57657657657657
ParaÃ±aque,Other / Non-Collision,3,2.702702702702702
ParaÃ±aque,Stall / Mechanical Failure,23,20.72072072072072
Pasay,Active Collision,328,73.70786516853933
Pasay,Other / Non-Collision,36,8.089887640449438
Pasay,Stall / Mechanical Failure,81,18.202247191011235
Pasig,Active Collision,1267,73.53453279164248
Pasig,Other / Non-Collision,43,2.4956471271038887
Pasig,Stall / Mechanical Failure,413,23.969820081253626
Quezon City,Active Collision,6626,75.94269340974212
Quezon City,Other / Non-Collision,243,2.785100286532951
Quezon City,Stall / Mechanical Failure,1856,21.27220630372493
San Juan,Active Collision,88,72.72727272727273
San Juan,Other / Non-Collision,5,4.132231404958678
San Juan,Stall / Mechanical Failure,28,23.140495867768596
Taguig,Active Collision,27,75.0
Taguig,Stall / Mechanical Failure,9,25.0
Unknown,Active Collision,114,60.962566844919785
Unknown,Other / Non-Collision,21,11.229946524064172
Unknown,Stall / Mechanical Failure,52,27.807486631016044
Valenzuela,Active Collision,5,100.0

### `outputs/tables/rq3_overall_proportions.csv`

```csv
incident_category,count,pct
Active Collision,12787,73.86206099815156
Stall / Mechanical Failure,3964,22.897412199630317
Other / Non-Collision,561,3.2405268022181146
```

### `outputs/tables/rq3_stall_vs_collision_chi2.csv`

```csv
chi2,p_value,dof,cramers_v,n_vehicle_mentions
1944.1557743987914,0.0,4,0.26845824907165194,26976
```

### `outputs/tables/rq3_vehicle_by_category_crosstab.csv`

```csv
vehicle_categories,Active Collision,Other / Non-Collision,Stall / Mechanical Failure
Motorcycle,3552,20,5
Other Vehicle,26,102,46
Private Car / SUV / AUV / Van / Taxi,10417,78,1817
Public Utility / Bus / Jeep,6368,42,1478
Truck / Heavy & Cargo,2012,10,1255
Unknown,67,352,13
```

## 9. Anomalies and inconsistencies

1. RQ1 city test dof 12 implies 13 retained city categories, but RQ2 uses 14 retained LGU cities. These are different subsets with different filtering rules.
2. RQ1 valid-time n is 17,190; city test n is 17,183. The 7-row difference is Malabon 4 plus Navotas 3.
3. RQ1 city test retains `Unknown` but RQ2 excludes `Unknown` through `LGU_Matched == False`.
4. RQ2 uses 14 matched named LGUs, while `lgu_final.csv` contains 17 LGUs. Las Piñas, Muntinlupa, and Pateros have no traffic records and therefore are absent.
5. `lgu_final.csv` has 17 rows, but the README says the raw LGU file has 18 rows because it includes an aggregate `Total` row. The final file removes `Total`.
6. There is no duplicate LGU city in `lgu_final.csv`.
7. Makati and Mandaluyong back-calculated populations exactly match their LGU population values within floating-point rounding.
8. RQ2 combines 2018–2020 incident counts with 2024 population denominators, as noted at `README.md:166-171`.
9. RQ1 observed-date coverage is only 715 of 1,096 calendar days in 2018–2020, leaving 381 gap days. Exposure is based on observed valid-time dates, not the full calendar.
10. The day-period chi-square n is 17,190, but the city-period chi-square n is 17,183. Missing-time-row count is 122 in both tests.
11. RQ1’s day-period phi is 0.030804996922914926; RQ1’s city-period Cramer’s V is 0.04229540723115633. These are small coefficients under the assumptions and grouping used.
12. RQ3 overall counts total 17,312 incidents; the vehicle cross-tab contains 26,976 mentions in the stall-versus-collision test and is not an incident count.
13. RQ3 Cramer's V = 0.26845824907165194 for the chi-square table, but the reported p-value is `0.0`, likely table/underflow display rather than an exact zero in a probability sense.
14. One incident can receive multiple vehicle categories, as demonstrated by `src/analysis.py:250-254` and the test in `tests/test_analysis.py:26-32`.
15. The test `tests/test_analysis.py` expects the vehicle cross-tab for six synthetic incidents to total 7 mentions, confirming that table counts are multi-mention.
16. RQ3 incident classification is keyword-based and order-dependent: `STALL` is checked before active-collision keywords.
17. `MC` is a substring token in the motorcycle rule, so matching may be broad and can overlap other text patterns.
18. Vehicle categorization is keyword-based and no priority is assigned; a string can match multiple categories, although each category is appended once.
19. The traffic file contains 187 `Unknown` city rows; RQ2 excludes them, and RQ1 keeps time-valid unknown-city rows in the city test.
20. Las Piñas, Muntinlupa, and Pateros are LGUs in `lgu_final.csv` but have 0 matched traffic records.
21. The 2018–2020 MMDA Twitter-derived source is vulnerable to reporting bias, missing reports, and platform-derived location/time errors.
22. `README.md:70` says the traffic coverage is 2018–2020, but RQ1 observed dates do not cover all 1,096 calendar days.
23. The exact definition of `High_Accuracy` is not documented in `README.md:96-100`.
24. Some raw missing values are substantial: 122 times, 187 cities, 857 directions, 687 lanes blocked, and 432 involved fields, according to `README.md:158-166`.
25. Raw traffic has 17,312 rows and 13 columns; raw LGU has 18 rows and 8 columns including `Total`, according to `README.md:158-166`.
26. The README states that the processed datasets drop `Tweet`, so any original tweet text is absent from cleaned and final CSVs.
27. The source license and redistribution status are not verified in `DATA.md`; the raw Kaggle data and Kaggle-derived processed data should not be assumed redistributable.
28. Output-table encoding contains visible `ParaÃ±aque` text in the raw CSV dump, while `lgu_final.csv` and the source code use `Parañaque`. This is a character-encoding/display anomaly that should be checked before publication.
29. The `rq1_city_time_day_summary.csv` omits a Valenzuela weekend-rush row because no such grouped incident exists; the physical CSV has no zero-count synthetic row.
30. RQ1 rush-window comments and code include exact 09:00:00 and 19:00:00 endpoints, while the displayed prose window can be read as excluding the final hour boundaries. The code is the source of truth.
31. RQ1 exposure-hour normalization assumes 18 off-peak hours and 6 rush-hour hours per observed date, not elapsed real calendar time.
32. RQ2 reports rates per 2024 population for incidents from 2018–2020 and does not establish exposure risk tied to matched contemporaneous populations.
33. The RQ2 Pearson r is -0.0002640299782071462 and Spearman rho is 0.01764066981571884, both with high p-values, so no strong linear or monotonic density association is observed in this sample.
34. RQ2 Makati and Mandaluyong have the highest residual/rate values, but these are descriptive residuals, not causal high-risk estimates.
35. The OLS intercept is 154.9325748411592 and slope is -0.000007153265194420946 in `rq2_correlation_summary.csv`, while city-level values show the model details in `rq2_city_density_rates.csv`.
36. The exact p-value in `rq3_stall_vs_collision_chi2.csv` is 0.0 as stored, not a manual rounding of a small positive value.

## Factual summary

I created `report/facts_pack.md` using only the repository README, source code, existing LGU final file, and generated CSV tables. I reconciled RQ1 and RQ2 city counts, calculated exposure-date gaps and RQ1 effect sizes, back-calculated Makati and Mandaluyong populations, documented RQ3 keyword rules and mention-based counts, pasted the generated tables, quoted the README research questions, and listed discovered anomalies. I did not run or modify the analysis pipeline, and I did not change code, data, notebooks, tables, figures, or any document other than this facts pack.
