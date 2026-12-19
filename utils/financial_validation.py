def validate_cash_flows(cash_flows):
    if not cash_flows: return ["At least one cash flow is required."]
    errors=[]
    if not any(x<0 for x in cash_flows): errors.append("Include an investment/outflow.")
    if not any(x>0 for x in cash_flows): errors.append("Include at least one inflow.")
    return errors
