# ECO346 Assignment 3: Solar power across the world

**Registration number:** FA24-BED-037
**Focus country:** k = ((37 - 1) mod 217) + 1 = 37, **China (CHN)**
**Language:** Python. Run `python code/assignment3.py` from this folder. All data is read from the course repository.

## Question 1. Joining data to a world map

**1.1** Countries left in 2023: **210**

**1.2** Map units (out of 177) that receive a value:

| Key | Units with a value |
|---|---|
| ISO_A3 | 167 |
| ISO_A3_EH | **169** (best key) |
| ADM0_A3 | 167 |

**1.3** Map units with no value (Antarctica excluded), 7 in total: Western Sahara, French Southern and Antarctic Lands, Lesotho, Ukraine, Northern Cyprus, Somaliland, Kosovo.
Data rows with no map unit: **41**

TODO: WRITE YOUR ANSWER HERE (max 80 words)

**1.4** China, 2023: **6.2%** (6.177). Map unit after the join: **yes**.

**1.5**

![Solar share 2023](figures/q1_solar_2023_equal_earth.svg)

## Question 2. Projections change what a map says

**2.1** Share of total area, Antarctica excluded (%):

| Continent | Web Mercator (EPSG:3857) | Equal Earth (EPSG:8857) |
|---|---|---|
| Africa | 10.2 | 22.2 |
| Asia | 14.4 | 23.1 |
| Europe | 31.1 | 17.1 |
| North America | 34.6 | 18.1 |
| Oceania | 3.3 | 6.3 |
| South America | 6.4 | 13.2 |
| Seven seas (open ocean) | 0.0 | 0.0 |

**2.2**

![Two projections](figures/q2_mercator_vs_equal_earth.svg)

**2.3**

TODO: WRITE YOUR ANSWER HERE (max 100 words)

## Question 3. Mapping change

**3.1** Change = 2023 minus 2013, in percentage points.

| Item | Result |
|---|---|
| Countries on the map with a change | 169 |
| Countries that fall | 1 (Slovakia, -0.004) |
| Largest increase | Palestine, +40.0 |
| China | +6.0 (from 0.154 to 6.177) |

**3.2** Palette: sequential.

![Change 2013 to 2023](figures/q3_change_2013_2023.svg)

**3.3**

TODO: WRITE YOUR ANSWER HERE (max 80 words)

## Bonus. Dorling cartogram

![Dorling cartogram](figures/bonus_dorling_2023.svg)

TODO: WRITE YOUR ANSWER HERE (max 80 words)
