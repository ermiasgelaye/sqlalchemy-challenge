# Surfs Up! Hawaii Climate Analysis and API

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.x-D71F00?logo=sqlalchemy&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Last commit](https://img.shields.io/github/last-commit/ermiasgelaye/sqlalchemy-challenge)

Planning a vacation in Honolulu? This project explores **7½ years of weather data (2010–2017) from 9 Hawaiian weather stations** with SQLAlchemy and Pandas, then serves the results through a **Flask JSON API**.

![Surfs up](Images/surfs-up.png)

## Key findings

- **Hawaii really is mild all year.** June averages **74.9 °F** and December **71.0 °F**, a gap of under 4 °F.
- **The difference is small but statistically real.** An unpaired t-test (June n = 1,700 vs. December n = 1,517) gives t = 31.6, p < 0.001. An unpaired test is the right choice because the two months are independent samples.
- **The busiest station is `USC00519281`** (Waihee). About three-quarters (76%) of its readings in the last 12 months fall between 70 and 80 °F.

## 1. Climate analysis ([`climate.ipynb`](climate.ipynb))

The SQLite database is reflected into `Station` and `Measurement` ORM classes with `automap_base()` and queried with SQLAlchemy.

### Precipitation: last 12 months

![Precipitation](Images/Precipitation_Plot.png)

### Temperature at the most active station: last 12 months

![Station histogram](Images/station_Plot.png)

### June vs. December temperatures

![June vs December](Images/june_dec_scatterplot_histogram.png)

### Trip temperature forecast

The min, average and max temperature for the trip dates in the previous year. The bar shows the average, and the error bar spans TMAX − TMIN.

![Trip average temperature](Images/Trip_Avg_Temp.png)

### Daily normals for the trip

Historical averages of the daily min, average and max temperature for each calendar day of the trip.

![Daily normals](Images/daily_normals.png)

## 2. Climate API ([`app.py`](app.py))

| Route | Returns |
|---|---|
| `/` | Home page listing every route |
| `/api/v1.0/precipitation` | `[{date: prcp}, …]` for the last 12 months of data |
| `/api/v1.0/stations` | All 9 stations with name, latitude, longitude and elevation |
| `/api/v1.0/tobs` | `[{date: temp}, …]` for the last 12 months at the most active station |
| `/api/v1.0/<start>` | `[TMIN, TAVG, TMAX]` for all dates ≥ `start` |
| `/api/v1.0/<start>/<end>` | `[TMIN, TAVG, TMAX]` for dates from `start` to `end`, inclusive |

Dates use the `YYYY-MM-DD` format. Example:

```bash
$ curl http://127.0.0.1:5000/api/v1.0/2016-08-23/2017-08-23
[58.0,74.59058295964125,87.0]
```

## Getting started

```bash
git clone https://github.com/ermiasgelaye/sqlalchemy-challenge.git
cd sqlalchemy-challenge
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python app.py                # API at http://127.0.0.1:5000
jupyter notebook climate.ipynb
```

To run with Flask's debug mode and auto-reloader, start the app with `FLASK_DEBUG=1 python app.py`.

## Project structure

```
sqlalchemy-challenge/
├── app.py                 # Flask API
├── climate.ipynb          # analysis notebook
├── requirements.txt
├── Resources/
│   ├── hawaii.sqlite      # database used by the app and the notebook
│   ├── hawaii_measurements.csv
│   └── hawaii_stations.csv
└── Images/                # charts and README images
```

## Author

**Ermias Gelaye** · [Portfolio](https://ermiasgelaye.github.io) · [GitHub](https://github.com/ermiasgelaye)
