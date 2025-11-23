import pandas as pd
from sqlalchemy import create_engine
import os
from clean_data import clean # import cleaning
import shutil
import logging

# configure logging
logging.basicConfig(
    filename="ingestion.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# connect to database
engine = create_engine("postgresql://postgres:admin@localhost:5432/ticks")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
QUARENTINE_DIR = os.path.join(BASE_DIR, "quarantine")

# make sure the quarantine folder exists
os.makedirs(QUARENTINE_DIR, exist_ok=True)

print("Looking for data in:", DATA_DIR)
print("Files found:", os.listdir(DATA_DIR))

def ingest_data():
    files = os.listdir(DATA_DIR)
    print(files)

    for file_name in files:
        path = os.path.join(DATA_DIR, file_name)
        print(f"Ingesting file: {file_name}")

        try:
            if file_name.lower().endswith(".csv"):
                df = pd.read_csv(path)
            elif file_name.lower().endswith(".json"):
                df = pd.read_json(path)
            elif file_name.lower().endswith((".xls", ".xlsx")):
                df = pd.read_excel(path)
            else:
                logging.warning(f"Skipping unsupported file type: {file_name}")
                continue

            # clean the data
            df_clean = clean(df)

            # write to PostgreSQL
            df_clean.to_sql("tick_sightings", engine, if_exists="append", index=False)
            print("Inserted", len(df), "rows")

        except Exception as e:
            logging.error(f"Failed to ingest {file_name}: {e}")
            # move bad file to quarantine folder
            shutil.move(path, os.path.join(QUARENTINE_DIR, file_name))
            print(f"Moved {file_name} to quarentine due to error.")

    print("ingestion complete.")

if __name__ == "__main__":
    ingest_data()