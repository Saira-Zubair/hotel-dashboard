"""Data loading, cleaning and filtering."""
import pandas as pd


def load_raw(path):
    return pd.read_csv(path)


def clean(df):
    """Clean the data. Unknown extra columns are kept as they are."""
    df = df.drop_duplicates().copy()
    for col in df.select_dtypes(exclude="number"):
        df[col] = df[col].str.strip()
    if "children" in df:
        df["children"] = df["children"].fillna(0).astype(int)
    if "country" in df:
        df["country"] = df["country"].fillna("Unknown")
    # A missing agent/company ID means none was involved.
    for col in ("agent", "company"):
        if col in df:
            df[col] = df[col].fillna(0).astype(int).astype(str).replace("0", "None")
    if "meal" in df:
        df["meal"] = df["meal"].replace("Undefined", "SC")
    guests = [c for c in ("adults", "children", "babies") if c in df]
    if guests:
        df["total_guests"] = df[guests].sum(axis=1)
        df = df[df["total_guests"] > 0]
    if "adr" in df:
        df = df[df["adr"].between(0, 1000)]  # drop impossible prices
    if "arrival_date_year" in df:
        text = (df["arrival_date_year"].astype(str) + "-" + df["arrival_date_month"]
                + "-" + df["arrival_date_day_of_month"].astype(str))
        df["arrival_date"] = pd.to_datetime(text, format="%Y-%B-%d")
    if "stays_in_week_nights" in df:
        df["total_nights"] = df["stays_in_week_nights"] + df["stays_in_weekend_nights"]
    if {"adr", "total_nights", "is_canceled"} <= set(df):
        df["revenue"] = df["adr"] * df["total_nights"] * (1 - df["is_canceled"])
    return df.reset_index(drop=True)


def apply_filters(df, dates=None, categories=None, num_col=None, num_range=None,
                  multi_col=None, multi_values=None, search=""):
    mask = pd.Series(True, index=df.index)
    if dates:
        mask &= df["arrival_date"].between(*map(pd.Timestamp, dates))
    for col, values in (categories or {}).items():
        if values:
            mask &= df[col].isin(values)
    if num_col:
        mask &= df[num_col].between(*num_range)
    if multi_values:
        mask &= df[multi_col].isin(multi_values)
    if search:
        text = df.select_dtypes(exclude=["number", "datetime"])
        found = pd.Series(False, index=df.index)
        for col in text:
            found |= text[col].str.contains(search, case=False, regex=False, na=False)
        mask &= found
    return df[mask]
