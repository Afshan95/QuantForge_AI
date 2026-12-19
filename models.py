import math

def npv(rate, cash_flows):
    if rate <= -1:
        raise ValueError("Discount rate must be greater than -100%.")
    return sum(cf / ((1 + rate) ** t) for t, cf in enumerate(cash_flows))

def irr(cash_flows, low=-0.99, high=10.0, tol=1e-7, max_iter=1000):
    if not (any(x < 0 for x in cash_flows) and any(x > 0 for x in cash_flows)):
        raise ValueError("IRR requires at least one negative and one positive cash flow.")
    def f(r): return npv(r, cash_flows)
    fl, fh = f(low), f(high)
    if fl * fh > 0:
        raise ValueError("IRR is not bracketed in the supported range.")
    for _ in range(max_iter):
        mid=(low+high)/2
        fm=f(mid)
        if abs(fm)<tol or abs(high-low)<tol: return mid
        if fl*fm <= 0: high=mid; fh=fm
        else: low=mid; fl=fm
    return (low+high)/2

def capm(risk_free_rate, beta, market_return):
    return risk_free_rate + beta * (market_return-risk_free_rate)

def wacc(equity, debt, cost_equity, cost_debt, tax_rate):
    total=equity+debt
    if total <= 0: raise ValueError("Equity plus debt must be positive.")
    if not 0 <= tax_rate <= 1: raise ValueError("Tax rate must be between 0 and 1.")
    return equity/total*cost_equity + debt/total*cost_debt*(1-tax_rate)

def dcf_valuation(forecast_fcfs, discount_rate, terminal_growth):
    if not forecast_fcfs: raise ValueError("Provide at least one forecast cash flow.")
    if discount_rate <= terminal_growth: raise ValueError("Discount rate must exceed terminal growth.")
    if discount_rate <= -1: raise ValueError("Discount rate must exceed -100%.")
    pv_explicit=sum(cf/(1+discount_rate)**t for t,cf in enumerate(forecast_fcfs, start=1))
    terminal=forecast_fcfs[-1]*(1+terminal_growth)/(discount_rate-terminal_growth)
    pv_terminal=terminal/(1+discount_rate)**len(forecast_fcfs)
    return {"pv_explicit_cash_flows":pv_explicit,"terminal_value":terminal,
            "present_value_terminal":pv_terminal,"enterprise_value":pv_explicit+pv_terminal}
