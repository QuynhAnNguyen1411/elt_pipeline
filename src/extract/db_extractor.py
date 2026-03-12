import psycopg2
from psycopg2 import pool
import pandas as pd
import logging

logger = logging.getLogger(__name__)
connection_pool = psycopg2.pool.SimpleConnectionPool(
    minconn=1,
    maxconn=5,
    host="localhost",
    port=5432,
    database="assignment_01",
    user="postgres",
    password="matkhaumoi123"
)
try:
    connection_pool = psycopg2.pool.SimpleConnectionPool(
        minconn=1,
        maxconn=5,
        host="localhost",
        port=5432,
        database="assignment_01",
        user="postgres",
        password="matkhaumoi123"
    )
    logger.info("Khởi tạo connection pool thành công (min=1, max=5)")
except Exception as e:
    logger.exception(f"Không thể khởi tạo connection pool: {e}")
    connection_pool = None


def db_extractor():
    try:
        conn = connection_pool.getconn()
        logger.debug("Lấy connection từ pool thành công")
        with conn.cursor() as cursor:
            cursor.execute("SELECT customer_id, name, email, city, registration_date FROM customers")
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(rows, columns=columns)
            logger.info(f"DB OK - {len(df)} customers loaded")
            return df

    except psycopg2.OperationalError as e:
        logger.error(f"Lỗi kết nối DB: {e}")  # ✅ Tách lỗi kết nối
        return None
    except psycopg2.ProgrammingError as e:
        logger.error(f"Lỗi câu lệnh SQL: {e}")  # ✅ Tách lỗi SQL sai
        return None
    except Exception as e:
        logger.exception(f"Lỗi không xác định: {e}")
        return None
    finally:
        if conn:  # ✅ Chỉ putconn nếu conn đã được lấy thành công
            connection_pool.putconn(conn)
            logger.debug("Đã trả connection về pool")

if __name__ == "__main__":
    df = db_extractor()
    print(df)