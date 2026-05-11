#!/usr/bin/env python
# coding: utf-8

import pandas as pd
import click
from sqlalchemy import create_engine
from tqdm.auto import tqdm

dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64"
}

parse_dates = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
]


def ingest_data(url: str,
        engine,
        target_table: str,
        chunksize: int = 100000,
) -> pd.DataFrame:
    
    df_iter = pd.read_csv(
        url,
        dtype=dtype,
        parse_dates=parse_dates,
        iterator=True,
        chunksize=chunksize
    )

    first = True
    for df_chunk in tqdm(df_iter):
        if first:
            df_chunk.head(n=0).to_sql(name=target_table, con=engine, if_exists='replace')
            print(f"Table {target_table} created")
            first = False
        df_chunk.to_sql(name=target_table, con=engine, if_exists='append')
    print(f'done ingesting to {target_table}')
    


@click.command()
@click.option("--pg-user", default="root", show_default=True, help="Postgres user")
@click.option("--pg-password", "pg_password", "--pg-pass", default="root", show_default=True, help="Postgres password")
@click.option("--pg-host", default="localhost", show_default=True, help="Postgres host")
@click.option("--pg-port", default=5432, show_default=True, type=int, help="Postgres port")
@click.option("--pg-db", default="ny_taxi", show_default=True, help="Postgres database name")
@click.option("--chunksize", default=100000, show_default=True, type=int, help="Chunk size for CSV ingestion")
@click.option("--year", default=2021, show_default=True, type=int, help="Dataset year")
@click.option("--month", default=1, show_default=True, type=int, help="Dataset month")
@click.option("--target-table", default="yellow_taxi_data", show_default=True, help="Target table name")

def run(pg_user, pg_password, pg_host, pg_port, pg_db, chunksize, year, month, target_table):
    #target_table = f'{target_table}_{year}_{month}'
    engine = create_engine(f"postgresql://{pg_user}:{pg_password}@{pg_host}:{pg_port}/{pg_db}")
    prefix = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/"
    url = f"{prefix}/yellow_tripdata_{year:04d}-{month:02d}.csv.gz"

    ingest_data(
        url=url,
        engine=engine,
        target_table=target_table,
        chunksize=chunksize,
    )

#print(pd.io.sql.get_schema(df, name='yellow_taxi_data', con=engine))
#df.head(n=0).to_sql(name='yellow_taxi_data', con=engine, if_exists='replace')

if __name__ == "__main__":
    run()