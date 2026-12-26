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
.stApp, [data-testid="stHeader"] {background:#fff; color:#1F2937;}
[data-testid="stSidebar"] {background:#F8FAFC; border-right:1px solid #E5E7EB;}
.block-container {max-width:1200px; padding-top:3.5rem;}
h1, h2, h3 {color:#0F172A !important; letter-spacing:-.02em;}
.nav {display:flex; flex-wrap:wrap; gap:1.8rem; align-items:center; padding:.6rem 0 1rem; border-bottom:1px solid #E5E7EB;}
.nav b {color:#0F172A; margin-right:auto; font-size:1.25rem;}
.nav a {color:#475569 !important; text-decoration:none; font-weight:500;}
.nav a:hover {color:#2563EB !important;}
.hero {text-align:center; padding:3.5rem 1rem 2.5rem;}
.hero h1 {font-size:2.6rem; margin:0;}
.hero p {color:#64748B; font-size:1.15rem; margin:.8rem 0 0;}
[data-testid="stMetric"] {background:#fff; border:1px solid #E5E7EB; border-radius:10px; padding:1rem 1.2rem;}
[data-testid="stMetric"] * {color:#0F172A;}
.footer {border-top:1px solid #E5E7EB; color:#64748B; text-align:center; padding:2rem 0; margin-top:3rem;}
html, [data-testid="stMain"] {scroll-behavior:smooth;}
</style>
<div class="nav"><b>StayInsights</b><a href="#overview" target="_self">Overview</a><a href="#trends" target="_self">Trends</a><a href="#guests" target="_self">Guests</a><a href="#prices" target="_self">Prices</a><a href="#relationships" target="_self">Relationships</a></div>
<div class="hero" id="overview"><h1>Understand your hotel bookings</h1>
<p>Explore bookings, prices and cancellations for a city hotel and a resort hotel in Portugal.</p></div>""",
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
for start in (0, 3):
    for col, (label, value) in zip(st.columns(3), kpis[start:start + 3]):
        col.metric(label, value)

sections = {
    "Trends over time": [charts.line, charts.area],
    "Who books": [charts.pie, charts.count, charts.bar, charts.histogram],
    "Prices and stays": [charts.scatter, charts.box, charts.violin],
}
info = [("trends", "How bookings and revenue change over time."),
        ("guests", "Who books, through which channel and how early."),
        ("prices", "What guests pay and how long they stay.")]
for (title, items), (anchor, text) in zip(sections.items(), info):
    st.header(title, anchor=anchor, divider=False)
    st.write(text)
    cols = st.columns(2)
    for i, chart in enumerate(items):
        with cols[i % 2].container(border=True):
            show(chart, data)

st.header("Relationships", anchor="relationships", divider=False)
st.write("How the numerical columns move together.")
with st.container(border=True):
    show(charts.heatmap, data)
with st.expander("View filtered data (first 500 rows)"):
    st.dataframe(data.head(500))
st.markdown('<div class="footer">StayInsights · Data: Hotel Booking Demand (Antonio, Almeida and Nunes, 2019), CC BY 4.0</div>',
            unsafe_allow_html=True)
