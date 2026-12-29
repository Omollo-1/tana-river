# Rainfall in the Upper Tana

![Mean annual rainfall in six periods](annual_rainfall.png)

| Period | Basin mean (mm per year) | Mean rainfall erosivity, R (MJ mm/ha/h/yr) |
|---|---|---|
| 1998-2000 | 992 | 3,781 |
| 2003-2005 | 971 | 3,743 |
| 2008-2010 | 952 | 3,491 |
| 2013-2015 | 1,112 | 4,745 |
| 2018-2020 | 1,611 | 10,164 |
| 2023-2025 | 1,397 | 7,481 |

Each assessment year stands for the three years ending in it, which evens out single wet or dry years. The last two periods were much wetter, and this drives much of the change in modelled soil loss.

- Data: CHIRPS, about 5 km. It is a satellite and gauge blend and has not been checked against local stations here.
- Erosivity (R) comes from annual rainfall with the Renard and Freimund (1994) equation, which was developed in the United States.
- Figures: [rainfall_by_period.csv](rainfall_by_period.csv)
- Made by [rusle/upper_tana.py](../rusle/upper_tana.py)
