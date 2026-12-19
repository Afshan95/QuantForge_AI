def moving_average_forecast(values, periods, window=3):
    values=list(map(float,values))
    if len(values)<1 or periods<1: raise ValueError("Historical values and forecast horizon are required.")
    if window<1 or window>len(values): raise ValueError("Window must be between 1 and number of observations.")
    history=values[:]
    forecasts=[]
    for _ in range(periods):
        pred=sum(history[-window:])/window
        forecasts.append(pred)
        history.append(pred)
    return forecasts
