import pandas as pd
import talib
'''
work very well with EUR/USD
 REQUIREMENTS
 ____________
 1.MACD (12,26,1)
 2.STOCHASTIC (5,3,3)
 3.EMA 5 TO CLOSE 
 4. EMA 5 TO OPEN
 5.
 
'''

class Systemone:
    def __init__(self,close, open):
        self.close=close
        self.open=open


    def get_macd(self):
        self.df=pd.DataFrame(self.close)
        self.df['macd'],self.df['macd_signal'],self.df['macd_hist']=talib.MACD(
               self.df['close'],
               fastperiod=12,
               slowperiod=26,
               signalperiod=1
        )
        if(self.df['macd'] > self.df['macd_signal']) & (self.df['macd'].shift(1) <= self.df['macd_signal'].shift(1)):
            return " bullish"
        elif ((self.df['macd'] < self.df['macd_signal']) & (self.df['macd'].shift(1) >= self.df['macd_signal'].shift(1))):
            return "bearish"
        else:

            return f'{self.df['macd']} , {self.df['macd_signal']}, {self.df['macd_hist']}'

    def get_stochastic(self,high,low,close):

        self.df['slowk'], self.df['slowd']=talib.STOCH(
            high,low, close,
            fastk_period=14,
            slowk_period=3,
            slowk_matype=0,
            slowd_period=3,
            slowd_matype=0
            )
        self.df['overbought']=self.df['slowk'] > 80
        self.df['oversold'] =self.df['slowk'] < 20

        if((self.df['slowk'] > self.df['slowd']) &  (self.df['slowk'].shift(1) <= self.df['slowd'].shift(1)) & 
          (self.df['slowk'] < 20)):
            return "buy signal"
        elif (    (self.df['slowk'] < self.df['slowd']) &  (self.df['slowk'].shift(1) >= self.df['slowd'].shift(1)) & 
              (self.df['slowk'] > 80)):
             return "sell signal "
        else:
            return "no signal"
    def get_ema(self,close,open):
        self.df['emaclose_20']=talib.EMA(close, timeperiod=5)
        self.df['emaopen_20']=talib.EMA(open, timeperiod=5)


        if (self.df['emaclose_20'] > self.df['emaopen_20']):
            return "bullish"
        elif(self.df['emaclose_20'] < self.df['emaopen_20']):
            return "bearish"
        else:
            return "no signal"