import math

def allocate_budget(projects, budget):
    # 0/1 knapsack with bounded-resolution currency units.
    if budget < 0: raise ValueError("Budget cannot be negative.")
    items=list(projects)
    scale=max(1.0, float(budget)/200000.0)
    capacity=int(float(budget)//scale)
    dp=[(0.0,[]) for _ in range(capacity+1)]
    for idx,item in enumerate(items):
        raw_cost=float(item["cost"])
        if raw_cost < 0: raise ValueError("Project costs cannot be negative.")
        cost=int(math.ceil(raw_cost/scale))
        benefit=float(item["benefit"])
        for cap in range(capacity,cost-1,-1):
            candidate=dp[cap-cost][0]+benefit
            if candidate>dp[cap][0]:
                dp[cap]=(candidate,dp[cap-cost][1]+[idx])
    chosen=[items[i] for i in dp[capacity][1]]
    return {"selected":chosen,"total_cost":sum(float(x["cost"]) for x in chosen),
            "total_benefit":sum(float(x["benefit"]) for x in chosen),"budget":budget}

