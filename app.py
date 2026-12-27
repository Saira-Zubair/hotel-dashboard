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
st.markdown("""<style>
.stApp, [data-testid="stHeader"] {background:#EFEDE8; color:#2B2A28;}
[data-testid="stSidebar"] {background:#232B30;}
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] label p {color:#F3F1EC !important;}
.block-container {max-width:100%; padding:4rem 1.2rem 1rem;}
[data-testid="stSidebar"] button[kind="headerNoPadding"], [data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] * {color:#F3F1EC !important;}
.top {display:flex; flex-wrap:wrap; justify-content:space-between; align-items:baseline; gap:.5rem;}
.top b {font-size:1.35rem; color:#1F1E1C;} .top span {color:#6F6A61; font-size:.85rem;}
[data-testid="stMetric"], [class*="st-key-card"] {background:#FAF9F6; border:1px solid #DDD8CE; border-radius:10px; padding:.6rem .8rem;}
[data-testid="stMetricLabel"] p {font-size:.75rem; color:#6F6A61;}
[data-testid="stMetricValue"] {font-size:1.5rem; color:#1F1E1C;}
@media (max-width:640px) {
  [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {flex-wrap:nowrap !important; gap:.4rem;}
  [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) > div {min-width:0 !important;}
  [data-testid="stMetric"] {padding:.4rem;} [data-testid="stMetricValue"] {font-size:1.1rem;}
}
</style>
<div class="top"><b>Hotel Booking Dashboard</b><span>City and resort hotel, Portugal</span></div>""",
            unsafe_allow_html=True)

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
for col, (label, value) in zip(st.columns(6), kpis):
    col.metric(label, value)

def card(chart, key):
    with st.container(key=f"card_{key}"):
        show(chart, data)


grid = [charts.line, charts.area, charts.pie,
        charts.bar, charts.count, charts.histogram,
        charts.scatter, charts.box, charts.violin]
for start in range(0, len(grid), 3):
    for i, col in enumerate(st.columns(3)):
        with col:
            card(grid[start + i], start + i)

card(charts.heatmap, "heatmap")
with st.expander("View filtered data (first 500 rows)"):
    st.dataframe(data.head(500))
