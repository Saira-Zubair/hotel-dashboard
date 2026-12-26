from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st

import charts
import filters

st.set_page_config(page_title="Hotel Booking Dashboard", layout="wide")
DATA = Path(__file__).parent / "data" / "hotel_bookings.csv"


@st.cache_data
def get_data():
    return filters.clean(filters.load_raw(DATA))


def show(chart, data):
    try:
        fig = chart(data)
        st.pyplot(fig)
        plt.close(fig)
    except (KeyError, ValueError) as err:
        st.info(f"Not enough data for this chart ({err}).")


df = get_data()
st.title("Hotel booking dashboard")
st.write("Bookings, prices and cancellations for a city hotel and a resort hotel in Portugal.")

# Changing the number in each key resets every widget.
n = st.session_state.setdefault("reset", 0)


def reset():
    st.session_state["reset"] += 1


with st.sidebar:
    st.header("Filters")
    st.button("Reset filters", on_click=reset)
    search = st.text_input("Search text (e.g. PRT, Online)", key=f"s{n}")
    low, high = df["arrival_date"].min().date(), df["arrival_date"].max().date()
    dates = st.date_input("Arrival date range", (low, high), low, high, key=f"d{n}")
    hotel = st.multiselect("Hotel", sorted(df["hotel"].unique()), key=f"h{n}")

    numeric = list(df.select_dtypes("number"))
    num_col = st.selectbox("Numerical column", numeric, numeric.index("adr"), key=f"nc{n}")
    lo, hi = float(df[num_col].min()), float(df[num_col].max())
    num_range = st.slider("Value range", lo, hi, (lo, hi), key=f"nr{n}{num_col}") if lo < hi else (lo, hi)

    text_cols = list(df.select_dtypes(exclude=["number", "datetime"]))
    multi_col = st.selectbox("Column to filter", text_cols,
                             text_cols.index("market_segment"), key=f"mc{n}")
    values = st.multiselect("Values", sorted(df[multi_col].unique()), key=f"mv{n}{multi_col}")

data = filters.apply_filters(
    df, dates if len(dates) == 2 else None, {"hotel": hotel},
    num_col, num_range, multi_col, values, search)

if data.empty:
    st.warning("No bookings match. Change or reset the filters.")
    st.stop()

kpis = [("Bookings", f"{len(data):,}"),
        ("Avg daily rate", f"€{data['adr'].mean():.0f}"),
        ("Highest rate", f"€{data['adr'].max():.0f}"),
        ("Lowest rate", f"€{data['adr'].min():.0f}"),
        ("Cancel rate", f"{data['is_canceled'].mean():.1%}"),
        ("Avg nights", f"{data['total_nights'].mean():.1f}")]
for col, (label, value) in zip(st.columns(len(kpis)), kpis):
    col.metric(label, value)

sections = {
    "Trends over time": [charts.line, charts.area],
    "Who books": [charts.pie, charts.count, charts.bar, charts.histogram],
    "Prices and stays": [charts.scatter, charts.box, charts.violin],
}
for title, items in sections.items():
    st.subheader(title)
    cols = st.columns(2)
    for i, chart in enumerate(items):
        with cols[i % 2]:
            show(chart, data)

st.subheader("Relationships")
show(charts.heatmap, data)
with st.expander("View filtered data (first 500 rows)"):
    st.dataframe(data.head(500))
