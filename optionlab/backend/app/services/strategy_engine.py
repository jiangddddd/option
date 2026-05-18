"""Option strategy calculation engine."""
from datetime import date, datetime
from typing import List, Dict, Any


def calculate_dte(expiration_date: Any) -> int:
    """Calculate days to expiration from a date, datetime, or YYYY-MM-DD string."""
    if isinstance(expiration_date, datetime):
        exp = expiration_date.date()
    elif isinstance(expiration_date, date):
        exp = expiration_date
    else:
        exp = datetime.fromisoformat(str(expiration_date).replace("Z", "+00:00")).date()
    today = date.today()
    return max((exp - today).days, 0)


def calculate_mid_price(bid: float, ask: float) -> float:
    """Calculate mid price between bid and ask."""
    return round((bid + ask) / 2, 2)


def calculate_annualized_yield(premium: float, strike: float, dte: int) -> float:
    """Calculate annualized yield based on premium and strike."""
    if dte <= 0 or strike <= 0:
        return 0.0
    return round((premium / strike) * (365 / dte) * 100, 2)


def scan_covered_call_opportunities(portfolio: List[Dict], option_chain: List[Dict]) -> List[Dict]:
    """Scan for Covered Call opportunities based on criteria."""
    opportunities = []
    for pos in portfolio:
        if pos["shares"] < 100 or not pos.get("enable_covered_call", True):
            continue
        symbol = pos["symbol"]
        current_price = pos["current_price"]
        cost_basis = pos["cost_basis"]
        for opt in option_chain:
            if opt["symbol"] != symbol or opt["option_type"] != "CALL":
                continue
            dte = calculate_dte(opt["expiration_date"])
            if not (21 <= dte <= 45):
                continue
            delta = opt["delta"]
            if not (0.15 <= delta <= 0.35):
                continue
            strike = opt["strike"]
            if strike <= current_price:
                continue
            spread = (opt["ask"] - opt["bid"]) / opt["mid_price"] if opt["mid_price"] > 0 else 0
            if spread > 0.15:
                continue
            if opt["open_interest"] <= 100:
                continue
            annual_yield = calculate_annualized_yield(opt["mid_price"], strike, dte)
            if annual_yield <= 10:
                continue
            max_contracts = pos["shares"] // 100
            premium_income = round(opt["mid_price"] * 100 * max_contracts, 2)
            called_away = round(((strike - cost_basis) / cost_basis) * 100, 2) if cost_basis > 0 else 0
            opp = {
                "symbol": symbol,
                "current_price": current_price,
                "expiration_date": opt["expiration_date"],
                "strike": strike,
                "option_type": "CALL",
                "bid": opt["bid"],
                "ask": opt["ask"],
                "mid_price": opt["mid_price"],
                "delta": delta,
                "theta": opt["theta"],
                "iv": opt["iv"],
                "open_interest": opt["open_interest"],
                "volume": opt["volume"],
                "premium_income": premium_income,
                "max_contracts": max_contracts,
                "annualized_yield": annual_yield,
                "called_away_return": called_away,
                "risk_level": generate_risk_level({"iv": opt["iv"], "delta": delta}),
                "ai_explanation": generate_ai_explanation({"type": "covered_call", "symbol": symbol, "strike": strike, "premium": opt["mid_price"], "contracts": max_contracts, "dte": dte}),
            }
            opportunities.append(opp)
    return sorted(opportunities, key=lambda item: item["annualized_yield"], reverse=True)


def scan_cash_secured_put_opportunities(watchlist: List[Dict], option_chain: List[Dict]) -> List[Dict]:
    """Scan for Cash Secured Put opportunities based on criteria."""
    opportunities = []
    symbols = {w["symbol"] for w in watchlist}
    for opt in option_chain:
        if opt["symbol"] not in symbols or opt["option_type"] != "PUT":
            continue
        dte = calculate_dte(opt["expiration_date"])
        if not (21 <= dte <= 45):
            continue
        delta = opt["delta"]
        if not (-0.35 <= delta <= -0.15):
            continue
        current_price = opt.get("current_price", 100)
        strike = opt["strike"]
        drop_pct = (current_price - strike) / current_price
        if not (0.05 <= drop_pct <= 0.20):
            continue
        if opt.get("iv_rank", 50) <= 40 or opt["open_interest"] <= 100:
            continue
        annual_yield = calculate_annualized_yield(opt["mid_price"], strike, dte)
        if annual_yield <= 10:
            continue
        cash_required = strike * 100
        premium_income = round(opt["mid_price"] * 100, 2)
        breakeven = round(strike - opt["mid_price"], 2)
        opp = {
            "symbol": opt["symbol"],
            "current_price": current_price,
            "expiration_date": opt["expiration_date"],
            "strike": strike,
            "option_type": "PUT",
            "bid": opt["bid"],
            "ask": opt["ask"],
            "mid_price": opt["mid_price"],
            "delta": delta,
            "theta": opt["theta"],
            "iv": opt["iv"],
            "open_interest": opt["open_interest"],
            "volume": opt["volume"],
            "cash_required": cash_required,
            "premium_income": premium_income,
            "breakeven_price": breakeven,
            "annualized_yield": annual_yield,
            "assignment_risk": "中等" if drop_pct > 0.15 else "较低",
            "ai_explanation": generate_ai_explanation({"type": "cash_secured_put", "symbol": opt["symbol"], "strike": strike, "premium": opt["mid_price"], "dte": dte}),
        }
        opportunities.append(opp)
    return sorted(opportunities, key=lambda item: item["annualized_yield"], reverse=True)


def calculate_covered_call_payoff(current_price: float, cost_basis: float, strike: float, premium: float, contracts: int) -> List[Dict[str, float]]:
    """Generate payoff curve for Covered Call at expiration."""
    data = []
    for price in range(int(strike * 0.7), int(strike * 1.3) + 1, 1):
        stock_pnl = (price - cost_basis) * contracts * 100
        premium_income = premium * 100 * contracts
        if price > strike:
            stock_pnl = (strike - cost_basis) * contracts * 100
        total = stock_pnl + premium_income
        data.append({"price": float(price), "profit": round(total, 2)})
    return data


def calculate_cash_secured_put_payoff(strike: float, premium: float, contracts: int) -> List[Dict[str, float]]:
    """Generate payoff curve for Cash Secured Put at expiration."""
    data = []
    for price in range(int(strike * 0.7), int(strike * 1.3) + 1, 1):
        if price >= strike:
            profit = premium * 100 * contracts
        else:
            profit = (premium - (strike - price)) * 100 * contracts
        data.append({"price": float(price), "profit": round(profit, 2)})
    return data


def detect_unusual_options(option_chain: List[Dict]) -> List[Dict]:
    """Detect unusual options activity."""
    unusual = []
    for opt in option_chain:
        oi = opt["open_interest"]
        vol = opt["volume"]
        if oi <= 0:
            continue
        ratio = vol / oi
        premium_volume = opt["mid_price"] * vol * 100
        if ratio > 3 and premium_volume > 500000:
            current_price = opt.get("current_price", 100)
            strike = opt["strike"]
            if strike > current_price * 1.05 and opt["option_type"] == "CALL":
                moneyness = "OTM"
            elif strike < current_price * 0.95 and opt["option_type"] == "PUT":
                moneyness = "OTM"
            elif abs(strike - current_price) / current_price < 0.05:
                moneyness = "ATM"
            else:
                moneyness = "ITM"
            unusual.append({
                "symbol": opt["symbol"],
                "expiration_date": opt["expiration_date"],
                "strike": strike,
                "option_type": opt["option_type"],
                "volume": vol,
                "open_interest": oi,
                "volume_oi_ratio": round(ratio, 2),
                "premium_volume": round(premium_volume, 2),
                "current_price": current_price,
                "moneyness": moneyness,
                "unusual_score": round(min(ratio * 10, 100), 2),
                "explanation": "三种可能解释：1）方向性下注；2）对冲保护；3）价差或组合交易的一部分。不能据此直接判断为单边看多或看空，需要结合成交分布和持仓变化观察。",
            })
    return sorted(unusual, key=lambda item: item["unusual_score"], reverse=True)


def generate_risk_level(opportunity: Dict) -> str:
    """Generate risk level based on option characteristics."""
    iv = opportunity.get("iv", 0.3)
    delta = abs(opportunity.get("delta", 0.25))
    if iv > 0.8 or delta > 0.35:
        return "高"
    elif iv > 0.5 or delta > 0.25:
        return "中"
    return "低"


def generate_ai_explanation(opportunity: Dict) -> str:
    """Generate simulated AI explanation text."""
    opp_type = opportunity.get("type", "")
    symbol = opportunity.get("symbol", "")
    strike = opportunity.get("strike", 0)
    premium = opportunity.get("premium", 0)
    contracts = opportunity.get("contracts", 1)
    dte = opportunity.get("dte", 30)
    if opp_type == "covered_call":
        return (
            f"【机会说明】\n这是一笔 {symbol} 的 Covered Call 收租机会，适合已经持有股票且愿意在 ${strike} 卖出的用户。\n\n"
            f"【收益测算】\n如果卖出 {contracts} 张合约，预计可收取约 ${round(premium * 100 * contracts, 2)} 美元权利金。\n\n"
            f"【主要风险】\n如果股价大幅上涨，股票可能被行权卖出，错过更高涨幅。\n\n"
            f"【适合情况】\n适合认为未来 {dte} 天股价温和上涨或震荡的情况。"
        )
    elif opp_type == "cash_secured_put":
        return (
            f"【机会说明】\n这是一笔 {symbol} 的 Cash Secured Put 低位接货机会，适合愿意在 ${strike} 买入股票的用户。\n\n"
            f"【接货成本】\n如果被指派，实际买入成本约为 ${round(strike - premium, 2)}。\n\n"
            f"【主要风险】\n如果股价大跌，用户仍然需要按行权价买入股票，可能出现账面亏损。\n\n"
            f"【适合情况】\n适合长期看好该股票，但不想追高买入的用户。"
        )
    return "该机会符合筛选条件，建议结合自身持仓和风险承受能力进行评估。"
