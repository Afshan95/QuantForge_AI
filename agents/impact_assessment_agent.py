def impact_guidance(context):
    return {"role":"Impact Assessment Agent","dimensions":["financial","economic","environmental","social","operational","strategic"],
            "method":"For each indicator capture baseline, unit, boundary, period, source, calculation method and whether measured, estimated or forecast.",
            "caution":"Do not combine dimensions into one score without explicit, justified weights."}
