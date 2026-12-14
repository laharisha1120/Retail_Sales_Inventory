"""Text report builder."""
from datetime import date

from . import analysis


def build_report(products, sales, reorder_level=20, top_n=5) -> str:
    df = analysis.sales_with_revenue(products, sales)
    totals = analysis.total_sales(df)
    lines = ["=" * 62, "  RETAIL SALES AND INVENTORY REPORT", f"  Generated: {date.today()}", "=" * 62, ""]
    lines += ["OVERALL", f"  Transactions : {totals['transactions']}",
              f"  Units sold   : {totals['units_sold']}", f"  Revenue      : {totals['revenue']:,.2f}", ""]
    if df.empty:
        lines += ["No sales data available.", ""]
    else:
        lines += ["MONTHLY REVENUE (months with no sales shown as 0)",
                  analysis.monthly_revenue(df).to_string(index=False), ""]
        lines += [f"TOP {top_n} PRODUCTS BY UNITS SOLD",
                  analysis.top_selling(df, top_n).to_string(index=False), ""]
        lines += ["REVENUE BY CATEGORY", analysis.revenue_by_category(df).to_string(index=False), ""]
    low = analysis.low_stock(products, reorder_level)
    lines.append(f"LOW-STOCK ALERTS (stock <= {reorder_level})")
    if low.empty:
        lines.append("  All products are above the reorder level.")
    else:
        lines.append(low[["product_id", "name", "stock", "shortfall", "supplier"]].to_string(index=False))
    lines.append("")
    return "\n".join(lines)
