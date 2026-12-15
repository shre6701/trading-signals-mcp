// Risk-based position sizing.
//
// shares = risk budget / loss per share at the stop, then capped so the
// position never costs more than the capital available.

const ROUND_TRIP_COST = 0.0054; // brokerage + taxes, as a share of position value

function positionSize({ capital, price, risk_pct = 2, stop_loss_pct = 8 }) {
  if (!(capital > 0) || !(price > 0) || !(risk_pct > 0) || !(stop_loss_pct > 0)) {
    throw new Error("capital, price, risk_pct and stop_loss_pct must all be positive");
  }
  const riskAmount = capital * (risk_pct / 100);
  const lossPerShare = price * (stop_loss_pct / 100);
  const byRisk = Math.floor(riskAmount / lossPerShare);
  const byCapital = Math.floor(capital / price);
  const shares = Math.min(byRisk, byCapital);
  const positionValue = shares * price;

  return {
    current_price: price,
    shares_to_buy: shares,
    capped_by_capital: byCapital < byRisk,
    position_value: Math.round(positionValue),
    risk_per_trade: Math.round(shares * lossPerShare),
    stop_loss_price: Math.round(price * (1 - stop_loss_pct / 100) * 100) / 100,
    estimated_cost: Math.round(positionValue * ROUND_TRIP_COST),
    pct_of_capital: Math.round((positionValue / capital) * 10000) / 100,
  };
}

export { positionSize, ROUND_TRIP_COST };
