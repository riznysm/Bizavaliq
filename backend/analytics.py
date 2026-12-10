
def calculate_profit(revenue, expenses):
    return revenue - expenses


def get_business_status(profit):
    if profit > 0:
        return "Profit"
    elif profit < 0:
        return "Loss"
    else:
        return "Break-even"


def analyze_business(products):
    total_revenue = 0
    total_expenses = 0
    best_product = None
    loss_products = []
    product_results = []

    for product in products:
        name = product["name"]
        revenue = product["revenue"]
        expenses = product["expenses"]

        profit = calculate_profit(revenue, expenses)
        status = get_business_status(profit)

        total_revenue += revenue
        total_expenses += expenses

        if best_product is None or revenue > best_product["revenue"]:
            best_product = product

        if profit < 0:
            loss_products.append(name)

        product_results.append({
            "name": name,
            "revenue": revenue,
            "expenses": expenses,
            "profit": profit,
            "status": status
        })

    total_profit = calculate_profit(
        total_revenue,
        total_expenses
    )

    if total_revenue > 0:
        profit_margin = (total_profit / total_revenue) * 100
    else:
        profit_margin = None

    return {
        "total_products": len(products),
        "total_revenue": total_revenue,
        "total_expenses": total_expenses,
        "total_profit": total_profit,
        "profit_margin": profit_margin,
        "best_product": best_product,
        "loss_products": loss_products,
        "business_status": get_business_status(total_profit),
        "products": product_results
    }
