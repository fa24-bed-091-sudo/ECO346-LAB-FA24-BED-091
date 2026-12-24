# ECO346 Lab Exam: FA24-BED-091

**Registration number:** FA24-BED-091  
**Focus country:** Ireland (k = 91)  
**Focus district:** Shikarpur, Sindh (k = 91, code 322)  
**Changes:** W1 (91 is odd) and D1 (91 mod 3 = 1)  
**Language:** Python

## Run

```
pip install -r requirements.txt
python code/world_change_w1.py
python code/district_change_d1.py
```

Both scripts read the data from the course repository and save the maps in `figures/`.

## Q13. World change W1: solar share in 2018 beside 2023

![Solar share 2018 and 2023](figures/w1_solar_share_2018_2023.svg)

| Item | 2018 | 2023 |
|---|---|---|
| Map units with a value (key `ISO_A3_EH`) | 171 | 169 |
| Ireland, solar share (%) | 0.06 | 2.06 |
| Units in the lightest class (below 1%) | 106 | 65 |

**Prediction:** about the same number of map units, and a lower share for Ireland.

**Comparison:** I was right on both points. The 2018 map has 171 units against 169 in 2023. The two extra are Ukraine and Lesotho, which have no 2023 value, so coverage is about the same. Ireland was at 0.06% in 2018 and 2.06% in 2023, so it moves up one class. The Chapter 7 idea is a shared color scale. With the same palette and limits, a darker color means a higher share in either year. In 2018, 106 units sit in the lightest class, against 65 in 2023. Separate scales would have hidden this growth.

## Q14. District change D1: food insecure if `fies_raw >= 5`

![Threshold 4 and threshold 5](figures/d1_threshold_4_and_5.svg)

| Item | `fies_raw >= 4` (Assignment 4) | `fies_raw >= 5` (D1) |
|---|---|---|
| Fisher-Jenks upper breaks (%) | 7.49, 14.80, 23.03, 31.97, 58.78 | 3.91, 8.71, 15.49, 28.64, 49.86 |
| Districts per class | 34, 44, 31, 12, 5 | 43, 42, 25, 14, 2 |
| Shikarpur, share (%) | 21.32 | 3.22 |
| Shikarpur, class | 3 | 1 |

Shares are weighted by `hhweight`, and households with a missing `fies_raw` are left out. Gilgit-Baltistan, Azad Jammu and Kashmir, Chagai, Jhal Magsi, Musakhel, Panjgur and Zhob are gray and labeled "not surveyed". Hatching marks the seven districts with fewer than 50 households: Awaran, Duki, Gwadar, Kohlu, Lasbela, Shaheed Sikandar Abad and Sherani.

**Prediction:** Shikarpur's share falls and its class stays the same.

**Comparison:** I was right that the share would fall, but wrong about the class. Shikarpur drops from 21.32% to 3.22%, because 21 of its 25 food-insecure households scored exactly 4. The first break also moved down, from 7.49% to 3.91%, but Shikarpur fell much further than most districts, so it went from class 3 to class 1. I missed how many scores sat at the cutoff. The Chapter 7 idea is classification: Fisher-Jenks classes depend on the data, so a class shows a district's place among the others, and the threshold and breaks are the mapmaker's choices.
