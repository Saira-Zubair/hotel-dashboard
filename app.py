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
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Inter:wght@300;400;500&display=swap');
.stApp, [data-testid="stHeader"] {background:#FAF9F6; color:#2B2A28;}
[data-testid="stSidebar"] {background:#F3F1EC; border-right:1px solid #E4E0D8;}
.stApp p, .stApp label, .nav a {font-family:'Inter',sans-serif;}
.stApp h1, .stApp h2, .stApp h3, .nav b {font-family:'Cormorant Garamond',Georgia,serif !important; font-weight:500 !important; color:#1F1E1C !important;}
.block-container {max-width:1140px; padding-top:4rem;}
.nav {display:flex; flex-wrap:wrap; gap:2.2rem; align-items:baseline; padding-bottom:1.1rem; border-bottom:1px solid #E4E0D8;}
.nav b {margin-right:auto; font-size:1.5rem;}
.nav a {color:#6F6A61 !important; text-decoration:none; font-size:.72rem; letter-spacing:.18em; text-transform:uppercase;}
.nav a:hover {color:#8C7355 !important;}
.hero {padding:4.5rem 0 3rem;}
.hero h1 {font-size:3.2rem; margin:0; padding:0;}
.hero p {color:#6F6A61; font-weight:300; font-size:1.05rem; margin-top:1rem;}
h2 {margin-top:3rem !important;}
[data-testid="stMetric"] {border-top:1px solid #CFC8BB; padding:1rem 0 1.4rem;}
[data-testid="stMetricLabel"] p {font-size:.7rem; letter-spacing:.16em; text-transform:uppercase; color:#6F6A61;}
[data-testid="stMetricValue"] {font-family:'Cormorant Garamond',Georgia,serif; font-size:2.4rem; color:#1F1E1C;}
.footer {border-top:1px solid #E4E0D8; color:#6F6A61; text-align:center; font-size:.8rem; padding:2rem 0; margin-top:4rem;}
html, [data-testid="stMain"] {scroll-behavior:smooth;}
@media (max-width: 640px) {
  .block-container {padding:3.5rem 1rem 2rem;}
  .nav {gap:.9rem; padding-bottom:.7rem;}
  .nav b {width:100%; font-size:1.2rem;}
  .nav a {font-size:.62rem; letter-spacing:.08em;}
  .hero {padding:1.2rem 0 .6rem;}
  .hero h1 {font-size:1.7rem !important;}
  .hero p {font-size:.85rem; margin-top:.4rem;}
  h2 {font-size:1.35rem !important; margin-top:.8rem !important;}
  [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {flex-wrap:nowrap !important; gap:.6rem;}
  [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) > div {min-width:0 !important;}
  [data-testid="stMetric"] {padding:.4rem 0;}
  [data-testid="stMetricLabel"] p {font-size:.55rem; letter-spacing:.06em;}
  [data-testid="stMetricValue"] {font-size:1.35rem;}
  .footer {margin-top:1.5rem;}
}
</style>
<div class="nav"><b>StayInsights</b><a href="#overview" target="_self">Overview</a><a href="#trends" target="_self">Trends</a><a href="#guests" target="_self">Guests</a><a href="#prices" target="_self">Prices</a><a href="#relationships" target="_self">Relationships</a></div>
<div class="hero" id="overview"><h1>The story behind every stay</h1>
<p>Bookings, prices and cancellations for a city hotel and a resort hotel in Portugal.</p></div>""",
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
        with cols[i % 2].container():
            show(chart, data)

st.header("Relationships", anchor="relationships", divider=False)
st.write("How the numerical columns move together.")
with st.container():
    show(charts.heatmap, data)
with st.expander("View filtered data (first 500 rows)"):
    st.dataframe(data.head(500))
st.markdown('<div class="footer">StayInsights · Data: Hotel Booking Demand (Antonio, Almeida and Nunes, 2019), CC BY 4.0</div>',
            unsafe_allow_html=True)
