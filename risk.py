import numpy as np
from .models import npv

def monte_carlo_npv(initial_outlay, base_cash_flows, discount_rate, downside=0.2, upside=0.25, runs=5000, seed=42):
    if runs < 100: raise ValueError("Use at least 100 simulation runs.")
    if not 0 <= downside <= 1 or upside < 0: raise ValueError("Invalid uncertainty bounds.")
    rng=np.random.default_rng(seed)
    base=np.asarray(base_cash_flows,dtype=float)
    draws=rng.triangular(base*(1-downside),base,base*(1+upside),size=(runs,len(base)))
    samples=np.array([npv(discount_rate,[-initial_outlay]+list(row)) for row in draws])
    return {"samples":samples,"mean":float(samples.mean()),"median":float(np.median(samples)),
            "p05":float(np.percentile(samples,5)),"p95":float(np.percentile(samples,95)),
            "probability_negative":float(np.mean(samples<0))}

def sensitivity_npv(initial_outlay, base_cash_flows, discount_rate, variations):
    rows=[]
    for factor in variations.get("cash_flow", [1.0]):
        for rate in variations.get("discount_rate", [discount_rate]):
            flows=[x*factor for x in base_cash_flows]
            rows.append({"cash_flow_factor":factor,"discount_rate":rate,
                         "npv":npv(rate,[-initial_outlay]+flows)})
    return rows
