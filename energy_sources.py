"""Normalize the two independently published data sources."""

import gzip
import hashlib
import io
import json
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent / "data"
FIRST_YEAR, LAST_YEAR = 2005, 2024
GDP_INDICATOR = "NY.GDP.PCAP.PP.KD"


def read_snapshot(name):
    """Check integrity against the downloaded source bytes."""
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    payload = gzip.decompress((DATA / f"{name}.gz").read_bytes())
    expected = manifest[name]
    if len(payload) != expected["bytes"] or hashlib.sha256(payload).hexdigest() != expected["sha256"]:
        raise ValueError(f"Snapshot changed: {name}")
    return payload


def api_rows(name):
    header, rows = json.loads(read_snapshot(name))
    if int(header["pages"]) != 1 or len(rows) != int(header["total"]):
        raise ValueError(f"Incomplete World Bank response: {name}")
    return rows


def read_ember():
    frame = pd.read_csv(io.BytesIO(read_snapshot("ember.csv")), low_memory=False)
    subset = frame.loc[
        frame["Area type"].eq("Country or economy")
        & frame["Year"].between(FIRST_YEAR, LAST_YEAR)
        & frame["Electricity source"].isin(["Wind and solar", "Total generation"]),
        ["ISO 3 code", "Year", "Area", "Electricity source", "Generation (TWh)", "Share of generation (%)"],
    ].rename(columns={
        "ISO 3 code": "code", "Year": "year", "Area": "economy",
        "Electricity source": "series", "Generation (TWh)": "generation",
        "Share of generation (%)": "published_share",
    })
    if subset.code.isna().any() or subset.duplicated(["code", "year", "series"]).any():
        raise ValueError("Missing or repeated Ember economy/year/series key")

    wind = subset.loc[subset.series.eq("Wind and solar"),
                      ["code", "year", "economy", "generation", "published_share"]]
    wind = wind.rename(columns={"generation": "wind_solar_twh"})
    total = subset.loc[subset.series.eq("Total generation"),
                       ["code", "year", "economy", "generation"]]
    total = total.rename(columns={"generation": "total_twh"})
    merged = total.merge(wind, on=["code", "year"], how="outer", validate="one_to_one",
                         suffixes=("_total", "_wind"))
    merged["economy"] = merged.pop("economy_total").fillna(merged.pop("economy_wind"))
    return merged


def read_world_bank():
    directory = pd.DataFrame(
        {"code": row["id"], "region": row["region"]["value"]}
        for row in api_rows("countries.json")
        if row["region"]["value"] != "Aggregates"
    )
    gdp = pd.DataFrame(
        {"code": row["countryiso3code"], "year": int(row["date"]), "gdp_ppp_pc": row["value"]}
        for row in api_rows("gdp.json")
        if row["indicator"]["id"] == GDP_INDICATOR
    )
    return gdp.merge(directory, on="code", how="inner", validate="many_to_one")
