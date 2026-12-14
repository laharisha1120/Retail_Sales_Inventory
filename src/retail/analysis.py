"""Pandas-based business summaries."""
import pandas as pd


def sales_with_revenue(products: pd.DataFrame, sales: pd.DataFrame) -> pd.DataFrame:
    """Join sales to products and add a 'revenue' column (after discount)."""
    if sales.empty:
        return pd.DataFrame(columns=[*sales.columns, "name", "category", "price", "revenue", "month"])
    df = sales.merge(products[["product_id", "name", "category", "price"]], on="product_id", how="left")
    df["revenue"] = (df["quantity"] * df["price"] * (1 - df["discount_pct"] / 100)).round(2)
    df["month"] = pd.to_datetime(df["sale_date"]).dt.to_period("M").astype(str)
    return df


def total_sales(df: pd.DataFrame) -> dict:
    return {
        "transactions": int(len(df)),
        "units_sold": int(df["quantity"].sum()) if len(df) else 0,
        "revenue": round(float(df["revenue"].sum()), 2) if len(df) else 0.0,
    }


def revenue_by_product(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby(["product_id", "name"], as_index=False)
             .agg(units_sold=("quantity", "sum"), revenue=("revenue", "sum"))
             .sort_values("revenue", ascending=False))
    out["revenue"] = out["revenue"].round(2)
    return out.reset_index(drop=True)


def top_selling(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Top-N products by units sold."""
    return revenue_by_product(df).sort_values(["units_sold", "revenue"], ascending=False).head(n).reset_index(drop=True)


def monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """Revenue per month. Months with no sales between first and last sale are shown as 0."""
    if df.empty:
        return pd.DataFrame(columns=["month", "revenue", "units_sold"])
    grouped = df.groupby("month").agg(revenue=("revenue", "sum"), units_sold=("quantity", "sum"))
    full = pd.period_range(grouped.index.min(), grouped.index.max(), freq="M").astype(str)
    grouped = grouped.reindex(full, fill_value=0)
    grouped.index.name = "month"
    grouped["revenue"] = grouped["revenue"].round(2)
    return grouped.reset_index()


def revenue_by_category(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    out["revenue"] = out["revenue"].round(2)
    return out.reset_index(drop=True)


def low_stock(products: pd.DataFrame, reorder_level: int) -> pd.DataFrame:
    """Products whose stock is at or below the reorder level, lowest stock first."""
    if reorder_level < 0:
        raise ValueError("reorder level cannot be negative")
    out = products[products["stock"] <= reorder_level].copy()
    out["shortfall"] = reorder_level - out["stock"]
    return out.sort_values(["stock", "product_id"]).reset_index(drop=True)
