def build_report(question, result):
    parts=["# QuantForge AI — Decision Analysis Report","",f"**Decision question:** {question}","","## Executive synthesis",result["summary"],"","## Agent outputs"]
    for name, output in result["agent_outputs"].items():
        parts += [f"### {name.replace('_',' ').title()}",str(output),""]
    parts += ["## Governance note","This report is decision support, not an investment approval. Record assumptions, sources, model version and reviewer sign-off."]
    return "\\n".join(parts)
