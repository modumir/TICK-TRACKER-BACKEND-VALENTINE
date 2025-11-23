import pandas as pd

def clean(df: pd.DataFrame) -> pd.DataFrame:
    # validate the schema, raise an error for malformed data entries
    required_cols = {"id", "date", "location", "species", "latinName"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {missing}")    
    
    # avoid mutating original dataframe
    df = df.copy()

    # drop rows that miss critical data
    df = df.dropna(subset=["id", "date", "location"])

    # convert types & normalise formatting
    df["id"] = df["id"].astype(str)
    df["location"] = df["location"].str.strip().str.title() 
    df["species"] = df["species"].fillna("").str.strip().str.title() 
    df["latinName"] = df["latinName"].fillna("").str.strip()  

    # validate dates
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])

    # drop duplicates
    df = df.drop_duplicates(subset=["id"])

    return df
