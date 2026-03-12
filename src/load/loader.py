from sqlalchemy import create_engine
import logging

logger = logging.getLogger(__name__)

try:
    engine = create_engine(
        "postgresql://postgres:matkhaumoi123@localhost:5432/assignment_01",
        pool_pre_ping=True  # ✅ Tự kiểm tra connection còn sống không trước khi dùng
    )
    logger.info("Khởi tạo SQLAlchemy engine thành công")
except Exception as e:
    logger.exception(f"Không thể khởi tạo engine: {e}")
    engine = None

def loader(df_final, daily_summary, category_summary):
    if engine is None:
        logger.error("Engine chưa khởi tạo, bỏ qua load")
        return
    logger.info("Bắt đầu load dữ liệu vào DB")

    try:
        logger.debug(f"fact_orders schema: {df_final.columns.tolist()}, rows: {len(df_final)}")
        df_final.to_sql(
            name="fact_orders",
            con=engine,
            if_exists="replace",
            index=False
        )
        logger.info(f"Loaded fact_orders: {len(df_final)} rows")

        logger.debug(f"daily_summary schema: {daily_summary.columns.tolist()}, rows: {len(daily_summary)}")
        daily_summary.to_sql(
            name="agg_daily_summary",
            con=engine,
            if_exists="replace",
            index=False
        )
        logger.info(f"Loaded daily_summary: {len(daily_summary)} rows")


        logger.debug(f"category_summary schema: {category_summary.columns.tolist()}, rows: {len(category_summary)}")
        category_summary.to_sql(
            name="agg_category_summary",
            con=engine,
            if_exists="replace",
            index=False
        )
        logger.info(f"Loaded category_summary: {len(category_summary)} rows")


        logger.info("Load hoàn tất: 3/3 bảng thành công")
    except Exception as e:
        logger.exception(f"Load error tại bảng đang xử lý: {e}")

if __name__ == "__main__":
    import pandas as pd
    from src.extract.api_extractor import api_extractor
    from src.extract.csv_extractor import csv_extractor
    from src.extract.db_extractor import db_extractor
    from src.transform.transformer import transform

    # Extract
    df_products = pd.DataFrame(api_extractor("https://fakestoreapi.com/products"))
    df_orders = csv_extractor("orders.csv")
    df_customers = db_extractor()

    # Transform
    df_final, daily_summary, category_summary = transform(df_orders, df_products, df_customers)

    # Load
    loader(df_final, daily_summary, category_summary)