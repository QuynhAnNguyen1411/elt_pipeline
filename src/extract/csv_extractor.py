import pandas as pd
import os
import logging

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def csv_extractor(filename: str) -> pd.DataFrame:
    required_columns = ["order_id", "customer_id", "product_id", "quantity", "order_date", "status"]
    filepath = os.path.join(BASE_DIR, "data", filename)

    logger.info(f"Bắt đầu đọc file CSV: {filepath}")

    try:
        df = pd.read_csv(filepath)
        logger.info(f"Đọc thành công: {len(df)} rows, {len(df.columns)} cols")
        logger.debug(f"Các cột hiện có: {df.columns.tolist()}")

        for item in required_columns:
            if item not in df.columns:
                logging.warning(f"Cảnh báo: Thiếu các cột bắt buộc: {item}")
                return None
        logger.info(f"CSV extract hoàn tất: trả về {len(df)} rows")
        return df[required_columns]


    except FileNotFoundError:
        logger.error(f"Không tìm thấy file: {filepath}")
    except pd.errors.EmptyDataError:
        logger.error(f"File CSV rỗng: {filepath}")  # ✅ Bắt thêm file rỗng
    except pd.errors.ParserError as e:
        logger.error(f"File CSV bị lỗi định dạng: {e}")  # ✅ Bắt thêm lỗi parse
    except Exception as e:
        logger.exception(f"Lỗi không xác định khi đọc CSV: {e}")  # ✅ exception để in traceback
    return None


if __name__ == "__main__":
    df = csv_extractor("orders.csv")
    print(df.shape)      # Phải ra (500, 6)
    print(df.head())

