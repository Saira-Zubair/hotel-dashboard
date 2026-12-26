# Hotel Booking Dashboard

## Install and run
    pip install -r requirements.txt
    streamlit run app.py

## Dataset
`data/hotel_bookings.csv`: Hotel booking demand (119,390 rows, 32 columns).
- Download: https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand
- Original authors: Antonio, Almeida and Nunes (2019), Data in Brief: https://doi.org/10.1016/j.dib.2018.11.126
- License: CC BY 4.0

## Cleaning
- Removed exact duplicate rows (31,994). There is no booking ID, so some may be real identical group bookings.
- Filled missing children, country, agent and company values.
- Removed bookings with no guests, and daily rates below 0 or above 1000.
- Built arrival_date, total_guests, total_nights and revenue (estimated as rate x nights, not canceled).

## Main insights (all data, after cleaning)
- The City Hotel cancels more (30%) than the Resort Hotel (23%).
- Online travel agents bring about 59% of bookings.
- Average daily rate peaks in August (about EUR 151) and is lowest in January (about EUR 70).
- Longer lead time goes with more cancellations: 10% (up to 11 days) vs 38% (over 125 days).

## Deployment
Live link: (https://hotel-bookingdashboard.streamlit.app/)
