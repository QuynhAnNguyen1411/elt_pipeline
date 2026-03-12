# Public API to get product list

# Call API --> Receive JSON --> Filter --> Return List
import requests
import json
import time
import logging
logger = logging.getLogger(__name__)
def api_extractor(url):
    logger.info(f"Bắt đầu gọi API: {url}")
    try:
        logger.debug("Đang gửi request...")
        response = requests.get(url, timeout=10)
        logger.debug(f"Nhận response: status={response.status_code}, "
                     f"size={len(response.content)} bytes")
        if response.status_code == 200:
            data = response.json()
            logger.info(f"API trả về {len(data)} sản phẩm")
            products_list = []

            for item in data:
                product = {
                    "id": item.get("id"),
                    "title": item.get("title"),
                    "price": item.get("price"),
                    "category": item.get("category"),
                    "rating_rate": item.get("rating", {}).get("rate"),
                    "rating_count": item.get("rating", {}).get("count")
                }
                products_list.append(product)
            logger.info(f"Extract hoàn tất: {len(products_list)} sản phẩm hợp lệ")
            time.sleep(1)
            return products_list
        if response.status_code != 200:
            logger.error(f"API trả về status {response.status_code}")
            time.sleep(1)
            return []
    except requests.exceptions.Timeout:
        logger.error("Lỗi: Request bị timeout.")
    except Exception as e:
        logger.error(f"Lỗi không xác định: {e}")
    time.sleep(1)
    return None

if __name__ == "__main__":
    result = api_extractor("https://fakestoreapi.com/products")
    print(len(result))   # Phải ra 20
    print(result[0])

