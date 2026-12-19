import pytest
from engines.models import npv, irr, capm, wacc, dcf_valuation
from engines.risk import monte_carlo_npv
from engines.forecasting import moving_average_forecast
from engines.optimisation import allocate_budget
from engines.impact import calculate_impact

def test_npv():
    assert npv(0,[-100,60,60])==20

def test_irr():
    assert irr([-100,60,60])==pytest.approx(0.13066,rel=1e-3)

def test_capm():
    assert capm(.1,1.2,.2)==pytest.approx(.22)

def test_wacc():
    assert wacc(60,40,.2,.1,.25)==pytest.approx(.15)

def test_dcf_rejects_invalid_growth():
    with pytest.raises(ValueError): dcf_valuation([10,12],.08,.08)

def test_monte_carlo_reproducible():
    a=monte_carlo_npv(100,[30,40,50],.1,runs=1000)
    b=monte_carlo_npv(100,[30,40,50],.1,runs=1000)
    assert a["mean"]==b["mean"]

def test_forecast():
    assert moving_average_forecast([1,2,3],2,3)==pytest.approx([2, 2.3333333333])

def test_budget():
    result=allocate_budget([{"name":"A","cost":5,"benefit":8},{"name":"B","cost":4,"benefit":6}],5)
    assert result["total_benefit"]==8

def test_impact():
    result=calculate_impact(2,100,0.5,10,1000)
    assert result["environmental"]["estimated_annual_emissions_avoided_kg_co2e"]==50
