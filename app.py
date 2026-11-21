"""Surfs Up! A Flask API for Honolulu, Hawaii climate data.

Run with:  python app.py   (then open http://127.0.0.1:5000)
"""
import datetime as dt
import os
from pathlib import Path

from dateutil.relativedelta import relativedelta
from flask import Flask, jsonify
from sqlalchemy import create_engine, func
from sqlalchemy.ext.automap import automap_base
from sqlalchemy.orm import Session

BASE_DIR = Path(__file__).resolve().parent

#################################################
# Database setup
#################################################
engine = create_engine(f"sqlite:///{BASE_DIR / 'Resources' / 'hawaii.sqlite'}")

# Reflect the existing database into ORM classes
Base = automap_base()
Base.prepare(autoload_with=engine)

Measurement = Base.classes.measurement
Station = Base.classes.station

#################################################
# Flask setup
#################################################
app = Flask(__name__, static_folder="Images", static_url_path="/images")


#################################################
# Helpers
#################################################
def one_year_before_last_measurement(session):
    """Return the date one year before the most recent measurement."""
    (latest,) = session.query(func.max(Measurement.date)).one()
    latest_date = dt.datetime.strptime(latest, "%Y-%m-%d").date()
    return latest_date - relativedelta(years=1)


#################################################
# Routes
#################################################
@app.route("/")
def welcome():
    """Home page listing every available API route."""
    return """
        <h1>Surfs Up! Climate API</h1>
        <p>A Flask API for Honolulu, Hawaii climate data (2010&ndash;2017).</p>
        <img width="600" src="/images/surfs-up.png" alt="Surfs up">
        <h2>Available routes</h2>
        <ol>
          <li><a href="/api/v1.0/precipitation">/api/v1.0/precipitation</a>
              &mdash; precipitation by date for the last 12 months of data</li>
          <li><a href="/api/v1.0/stations">/api/v1.0/stations</a>
              &mdash; weather stations and their details</li>
          <li><a href="/api/v1.0/tobs">/api/v1.0/tobs</a>
              &mdash; last 12 months of temperatures at the most active station</li>
          <li><a href="/api/v1.0/2017-08-01">/api/v1.0/&lt;start&gt;</a>
              &mdash; min, average and max temperature from a start date (YYYY-MM-DD)</li>
          <li><a href="/api/v1.0/2016-08-23/2017-08-23">/api/v1.0/&lt;start&gt;/&lt;end&gt;</a>
              &mdash; min, average and max temperature between two dates, inclusive</li>
        </ol>
    """


@app.route("/api/v1.0/precipitation")
def precipitation():
    """Precipitation by date for the last 12 months of data."""
    with Session(engine) as session:
        year_ago = one_year_before_last_measurement(session)
        rows = (
            session.query(Measurement.date, Measurement.prcp)
            .filter(Measurement.date >= year_ago)
            .all()
        )

    return jsonify([{date: prcp} for date, prcp in rows if prcp is not None])


@app.route("/api/v1.0/stations")
def stations():
    """All weather stations with their location and elevation."""
    with Session(engine) as session:
        rows = session.query(
            Station.station,
            Station.name,
            Station.latitude,
            Station.longitude,
            Station.elevation,
        ).all()

    return jsonify([
        {
            "station": station,
            "name": name,
            "latitude": latitude,
            "longitude": longitude,
            "elevation": elevation,
        }
        for station, name, latitude, longitude, elevation in rows
    ])


@app.route("/api/v1.0/tobs")
def tobs():
    """Last 12 months of temperature observations at the most active station."""
    with Session(engine) as session:
        year_ago = one_year_before_last_measurement(session)
        (most_active_station,) = (
            session.query(Measurement.station)
            .group_by(Measurement.station)
            .order_by(func.count().desc())
            .first()
        )
        rows = (
            session.query(Measurement.date, Measurement.tobs)
            .filter(Measurement.station == most_active_station)
            .filter(Measurement.date >= year_ago)
            .all()
        )

    return jsonify([{date: temp} for date, temp in rows if temp is not None])


@app.route("/api/v1.0/<start>", defaults={"end": None})
@app.route("/api/v1.0/<start>/<end>")
def temperature_stats(start, end):
    """[TMIN, TAVG, TMAX] for dates >= start, or between start and end inclusive."""
    with Session(engine) as session:
        query = session.query(
            func.min(Measurement.tobs),
            func.avg(Measurement.tobs),
            func.max(Measurement.tobs),
        ).filter(Measurement.date >= start)
        if end is not None:
            query = query.filter(Measurement.date <= end)
        stats = query.one()

    if any(value is None for value in stats):
        return "No temperature data found for the given date range. Try another date range."
    return jsonify(list(stats))


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
