import MetaTrader5 as mt5
import mplfinance as mpf
import talib
import pandas as pd
import pytz
import datetime
from mean_reversion import get_rsi,getdistance, get_zscore

if not mt5.initialize():
    print(" intialized failed(, error code) :",mt5.last_error())
    quit()

symbols = ["EURJPY","EURUSD","GPBUSD"]
timeframe = mt5.TIMEFRAME_H1
utc_tz = pytz.timezone("Etc/UTC")

for symbol in symbols:
    rates_pos = mt5.copy_rates_from_pos(symbol, timeframe, 0, 100)

# Option B: Get 50 bars starting from a specific UTC date
    date_from =datetime.datetime(2026, 12, 1, 0, 0, tzinfo=utc_tz)
    rates_from = mt5.copy_rates_from(symbol, timeframe, date_from, 50)

# Option C: Get all bars between two specific UTC dates
    date_to = datetime.datetime(2026, 12, 15, 0, 0, tzinfo=utc_tz)
    rates_range = mt5.copy_rates_range(symbol, timeframe, date_from, date_to)

    df = pd.DataFrame(rates_pos)

    print(df)

    mt5.shutdown()

    df['rsi']=get_rsi(df['close'])

    df['distance']=getdistance(df['close'])

    df['z_score']=get_zscore(df['close'])

    df["bb_upper"], df["bb_middle"], df["bb_lower"] = talib.BBANDS(
    df["close"],
    timeperiod=20,
    nbdevup=2,
    nbdevdn=2,
    matype=0,  # 0 = Simple Moving Average (SMA, standard default)
    )
# df["time"] = pd.to_datetime(df["time"], unit="s")

# # 2. Set 'time' as the DataFrame index
# df.set_index("time", inplace=True)

    print(df)


# df.rename(
#     columns={
#         "open": "Open",
#         "high": "High",
#         "low": "Low",
#         "close": "Close",
#         "tick_volume": "Volume",
#     },
#     inplace=True,
# )


# plot_df = df.iloc[-80:]

# add_plots=[
#     mpf.make_addplot(df["distance"], color="orange" ,width=1.2),
#      mpf.make_addplot(df["z_score"],color="purple", width=1.2),
#      mpf.make_addplot(
#          plot_df["bb_upper"], color="dodgerblue", linestyle="--", width=0.9
#      ),
#      mpf.make_addplot(
#         plot_df["bb_lower"], color="dodgerblue", linestyle="--", width=0.9
#      ),
#     # Z-Score sub-panel (panel=1)
#     mpf.make_addplot(
#         [2.0] * len(plot_df),
#         panel=1,
#         color="red",
#         linestyle=":",
#         width=0.8,
#         secondary_y=False,
#     ),
#     mpf.make_addplot(
#         [-2.0] * len(plot_df),
#         panel=1,
#         color="green",
#         linestyle=":",
#         width=0.8,
#         secondary_y=False,
#     ),
# ]


# mpf.plot(
#     plot_df,
#     type="candle",
#     style="charles",  # Built-in themes: 'charles', 'yahoo', 'nightclouds', 'binance'
#     title="EURUSD H1 - distance, BBANDS & Z-Score",
#     ylabel="Price",
#     volume=True,  # Automatically creates a Volume panel
#     addplot=add_plots,
#     panel_ratios=(4,1,1),  # Height ratio: (Main Chart, Volume, Z-Score)
    
# )

