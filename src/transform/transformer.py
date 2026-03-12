import pandas as pd
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def transform(df_orders, df_products, df_customers):
    logger.info(f"Bắt đầu transform: orders={len(df_orders)}, products={len(df_products)}, customers={len(df_customers)}")
    before_orders = len(df_orders)
    # Bước 1: Làm sạch
    # Xóa các dòng bị thiếu ở các cột quan trọng (order_id, customer_id, product_id)
    # Thêm vào trước to_datetime
    df_orders = df_orders.dropna(subset=["order_id", "customer_id", "product_id"])
    logger.debug(f"Sau to_datetime: dtype={df_orders['order_date'].dtype}")

    # Chuyển đổi order_date sang đúng kiểu datetime
    df_orders["order_date"] = pd.to_datetime(df_orders["order_date"])
    # Chuẩn hóa status về chữ thường (lowercase), loại bỏ khoảng trắng
    df_orders["status"] = df_orders["status"].str.lower().str.strip()
    logger.debug(f"Các giá trị status sau chuẩn hóa: {df_orders['status'].unique().tolist()}")

    # Bước 2: Validate
    # quantity phải > 0 (kiểm tra từ CSV)
    before = len(df_orders)
    df_orders = df_orders[df_orders["quantity"] > 0]
    dropped = before - len(df_orders)
    if dropped > 0:
        logger.warning(f"Dropped {dropped} rows vì quantity <= 0")
    else:
        logger.debug("Không có rows nào bị drop vì quantity")

    # order_date không được là ngày trong tương lai
    today = datetime.now()
    before = len(df_orders)
    df_orders = df_orders[df_orders["order_date"] <= today]
    dropped = before - len(df_orders)
    if dropped > 0:
        logger.warning(f"Dropped {dropped} rows vì ngày tương lai")
    else:
        logger.debug("Không có rows nào bị drop vì ngày tương lai")


    # price phải > 0 (kiểm tra sau khi merge với products từ API)
    df_products = df_products.rename(columns={"id": "product_id"})
    df_orders_products = pd.merge(df_orders, df_products, on="product_id", how="left")
    df_orders_products = df_orders_products[df_orders_products["price"] > 0]


    # Bước 3: Merge
    df_final = pd.merge(df_orders_products, df_customers, on="customer_id", how="left")
    unmatched_products = df_orders_products["price"].isna().sum()
    if unmatched_products > 0:
        logger.warning(f"{unmatched_products} orders không match được product")

    unmatched_customers = df_final["name"].isna().sum()
    if unmatched_customers > 0:
        logger.warning(f"{unmatched_customers} orders không match được customer")
    # Bước 4: Tính total_amount
    df_final["total_amount"] = df_final["quantity"] * df_final["price"]
    # Bước 5: Tạo summary
    daily_summary = df_final.groupby("order_date").agg(
        total_orders = ("order_id", "count"),
        total_revenue = ("total_amount", "sum"),
        avg_order_value = ("total_amount", "mean"),
    ).reset_index()


    # Tìm top_product cho từng category
    top_product = df_final.groupby(["category", "title"])["quantity"].sum()
    top_product = top_product.reset_index()
    top_product = top_product.loc[top_product.groupby("category")["quantity"].idxmax()]
    top_product = top_product[["category", "title"]].rename(columns={"title": "top_product"})

    category_summary = df_final.groupby("category").agg(
        total_orders = ("order_id", "count"),
        total_revenue = ("total_amount", "sum"),
    ).reset_index()

    category_summary = category_summary.merge(top_product, on="category", how="left")
    logger.info(
        f"Transform hoàn tất: {len(df_final)} rows, daily={len(daily_summary)} ngày, category={len(category_summary)} nhóm")

    return df_final, daily_summary, category_summary


if __name__ == "__main__":
    # Load 3 nguồn
    from src.extract.api_extractor import api_extractor
    from src.extract.csv_extractor import csv_extractor
    from src.extract.db_extractor import db_extractor

    df_products = pd.DataFrame(api_extractor("https://fakestoreapi.com/products"))
    df_orders = csv_extractor("orders.csv")
    df_customers = db_extractor()

    # Test transform
    df_final, daily_summary, category_summary = transform(df_orders, df_products, df_customers)
    print(df_final.shape)
    print(daily_summary.head())
    print(category_summary)