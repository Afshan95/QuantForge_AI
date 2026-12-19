def calculate_impact(net_jobs_created, annual_energy_reduction_kwh, emission_factor_kg_per_kwh,
                     annual_waste_reduction_kg, annual_operating_savings):
    values=[net_jobs_created,annual_energy_reduction_kwh,emission_factor_kg_per_kwh,
            annual_waste_reduction_kg,annual_operating_savings]
    if any(v<0 for v in values): raise ValueError("Impact inputs must be non-negative.")
    return {
        "social":{"net_jobs_created":int(net_jobs_created)},
        "environmental":{"annual_energy_reduction_kwh":float(annual_energy_reduction_kwh),
            "estimated_annual_emissions_avoided_kg_co2e":float(annual_energy_reduction_kwh*emission_factor_kg_per_kwh),
            "annual_waste_reduction_kg":float(annual_waste_reduction_kg)},
        "financial":{"annual_operating_savings_pkr":float(annual_operating_savings)},
        "data_quality_note":"User-provided estimates; document baseline, source, boundary, period and verification status."
    }
