def synthesise(question, context, outputs):
    lines=[f"### Decision question\\n{question}",
           "### Evidence status\\nThis workflow is a structured analytical checklist, not an autonomous investment approval.",
           "### Context supplied\\n"+(context or "No additional context supplied."),
           "### Agent findings"]
    for name,data in outputs.items():
        lines.append(f"**{name.replace('_',' ').title()}:** {data.get('analysis', data.get('method', data.get('status','Review')))}")
    lines.append("### Human review required\\nValidate source data, assumptions, tax treatment, financing structure, timing, scenario ranges and impact evidence before making a decision.")
    return "\\n\\n".join(lines)
