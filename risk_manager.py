import numpy as np
import pandas as pd
import talib

class RiskManager:
    def __init__(
        self,
        max_risk_per_trade: float = 0.01,     # 1% of equity per trade
        max_daily_drawdown: float = 0.03,     # 3% daily loss limit
        max_open_positions: int = 3,          # Max concurrent trades
        atr_period: int = 14,
        atr_sl_multiplier: float = 2.0,       # Stop-loss = 2x ATR
        risk_reward_ratio: float = 2.0        # Take-profit = 2x risk
    ):
        self.max_risk_per_trade = max_risk_per_trade
        self.max_daily_drawdown = max_daily_drawdown
        self.max_open_positions = max_open_positions
        self.atr_period = atr_period
        self.atr_sl_multiplier = atr_sl_multiplier
        self.risk_reward_ratio = risk_reward_ratio

    def check_account_health(self, current_equity: float, starting_day_equity: float, open_positions_count: int) -> tuple[bool, str]:
        """Gate 1: Verify circuit breakers and exposure limits."""
        if open_positions_count >= self.max_open_positions:
            return False, f"Max open positions reached ({open_positions_count}/{self.max_open_positions})"

        daily_pnl_pct = (current_equity - starting_day_equity) / starting_day_equity
        if daily_pnl_pct <= -self.max_daily_drawdown:
            return False, f"Daily drawdown limit breached ({daily_pnl_pct:.2%})"

        return True, "Account health OK"

    def calculate_atr_levels(self, df: pd.DataFrame, side: str) -> tuple[float, float]:
        """Gate 2: Compute dynamic Stop-Loss and Take-Profit using TA-Lib ATR."""
        atr = talib.ATR(
            df['high'].values,
            df['low'].values,
            df['close'].values,
            timeperiod=self.atr_period
        )[-1]

        if np.isnan(atr) or atr <= 0:
            raise ValueError("Insufficient data to compute valid ATR.")

        entry_price = df['close'].iloc[-1]
        sl_distance = atr * self.atr_sl_multiplier
        tp_distance = sl_distance * self.risk_reward_ratio

        if side.upper() == "BUY":
            stop_loss = entry_price - sl_distance
            take_profit = entry_price + tp_distance
        elif side.upper() == "SELL":
            stop_loss = entry_price + sl_distance
            take_profit = entry_price - tp_distance
        else:
            raise ValueError("Side must be 'BUY' or 'SELL'")

        return round(stop_loss, 5), round(take_profit, 5)

    def calculate_position_size(
        self,
        current_equity: float,
        entry_price: float,
        stop_loss: float,
        contract_size: float = 100000.0,  # 100,000 for Forex standard lot; 1.0 for Crypto/Stocks
        tick_value: float = 1.0,          # Value of 1.0 price move per contract
        min_lot: float = 0.01,
        lot_step: float = 0.01
    ) -> float:
        """Gate 3: Calculate exact volume based on fixed fractional risk."""
        risk_amount = current_equity * self.max_risk_per_trade
        price_risk = abs(entry_price - stop_loss)

        if price_risk == 0:
            return 0.0

        # Raw units/lots calculation
        raw_volume = risk_amount / (price_risk * contract_size * tick_value)

        # Normalize to broker's allowed lot step
        normalized_volume = np.floor(raw_volume / lot_step) * lot_step
        return round(max(normalized_volume, 0.0), 4) if normalized_volume >= min_lot else 0.0

    def evaluate_trade(
        self,
        df: pd.DataFrame,
        side: str,
        current_equity: float,
        starting_day_equity: float,
        open_positions_count: int,
        contract_size: float = 1.0
    ) -> dict:
        """Master execution gate."""
        allowed, reason = self.check_account_health(current_equity, starting_day_equity, open_positions_count)
        if not allowed:
            return {"approved": False, "reason": reason}

        entry_price = df['close'].iloc[-1]
        stop_loss, take_profit = self.calculate_atr_levels(df, side)
        volume = self.calculate_position_size(
            current_equity=current_equity,
            entry_price=entry_price,
            stop_loss=stop_loss,
            contract_size=contract_size
        )

        if volume <= 0:
            return {"approved": False, "reason": "Calculated volume below broker minimum lot size."}

        return {
            "approved": True,
            "side": side.upper(),
            "entry": entry_price,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "volume": volume,
            "risk_dollars": round(current_equity * self.max_risk_per_trade, 2)
        }
