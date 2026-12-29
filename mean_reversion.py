import talib



def get_rsi(close,period=50):
    rsi=talib.RSI(close, timeperiod=period)
    return rsi


def getdistance(close):
    ema_20=talib.EMA(close, timeperiod=20)
    distance= close -ema_20
    return(distance)

def get_zscore(close):
    mean=talib.SMA(close, timeperiod=50)
    std=talib.STDDEV(close,timeperiod=50, nbdev=1)
    z_score= (close - mean )/std

    return(z_score)