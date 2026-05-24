from __future__ import annotations

import boto3
import pandas as pd
from sqlalchemy import create_engine, text

from config import MINIO, postgres_url, s3_storage_options


SOURCE_TABLES = (
    "wells",
    "production",
    "well_telemetry",
    "well_targets",
    "pumps",
    "pump_sensors",
    "pump_failures",
    "deliveries",
    "drivers",
    "vehicles",
    "oil_stations",
)

PARTITION_COLUMNS = {
    "production": "date",
    "well_telemetry": "timestamp",
    "well_targets": "date",
    "pump_sensors": "timestamp",
    "pump_failures": "failure_date",
    "deliveries": "date",
}


class PostgresToMinioExport:
    def __init__(self) -> None:
        self.engine = create_engine(postgres_url())
        self.storage_options = s3_storage_options()

    def ensure_lake_bucket(self) -> None:
        client = boto3.client(
            "s3",
            endpoint_url=MINIO["endpoint_url"],
            aws_access_key_id=MINIO["aws_access_key_id"],
            aws_secret_access_key=MINIO["aws_secret_access_key"],
        )
        existing = {bucket["Name"] for bucket in client.list_buckets()["Buckets"]}
        if MINIO["bucket"] not in existing:
            client.create_bucket(Bucket=MINIO["bucket"])

    def load_source(self, table_name: str) -> pd.DataFrame:
        return pd.read_sql(text(f"SELECT * FROM {table_name}"), self.engine)

    def prepare_frame(self, table_name: str, frame: pd.DataFrame) -> pd.DataFrame:
        prepared = frame.copy()
        self.convert_known_date_columns(prepared)
        self.impute_numeric_columns(prepared)
        self.attach_partition_date(table_name, prepared)
        return prepared

    @staticmethod
    def convert_known_date_columns(frame: pd.DataFrame) -> None:
        for column in frame.columns:
            if column == "timestamp" or column == "date" or column.endswith("_date"):
                frame[column] = pd.to_datetime(frame[column])

    @staticmethod
    def impute_numeric_columns(frame: pd.DataFrame) -> None:
        numeric_columns = frame.select_dtypes(include="number").columns
        if len(numeric_columns) > 0:
            frame[numeric_columns] = frame[numeric_columns].fillna(frame[numeric_columns].median(numeric_only=True))

    @staticmethod
    def attach_partition_date(table_name: str, frame: pd.DataFrame) -> None:
        source_column = PARTITION_COLUMNS.get(table_name)
        if source_column is None:
            frame["dt"] = pd.Timestamp("2025-10-01").date()
        else:
            frame["dt"] = frame[source_column].dt.date

    def save_frame(self, table_name: str, frame: pd.DataFrame) -> None:
        bucket = MINIO["bucket"]
        frame.to_parquet(
            f"s3://{bucket}/bronze/{table_name}",
            engine="pyarrow",
            partition_cols=["dt"],
            index=False,
            storage_options=self.storage_options,
        )
        frame.to_csv(
            f"s3://{bucket}/csv/{table_name}.csv",
            index=False,
            storage_options=self.storage_options,
        )

    def export_one_table(self, table_name: str) -> None:
        raw = self.load_source(table_name)
        prepared = self.prepare_frame(table_name, raw)
        self.save_frame(table_name, prepared)
        print(f"{table_name} -> {len(prepared)} rows")

    def run(self) -> None:
        self.ensure_lake_bucket()
        for table_name in SOURCE_TABLES:
            self.export_one_table(table_name)


def main() -> None:
    PostgresToMinioExport().run()


if __name__ == "__main__":
    main()
