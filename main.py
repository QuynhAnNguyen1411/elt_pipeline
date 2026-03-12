import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


from src.utils.logger import setup_logger
setup_logger()

import pandas as pd
from src.extract.api_extractor import api_extractor
from src.extract.csv_extractor import csv_extractor
from src.extract.db_extractor import db_extractor
from src.transform.transformer import transform
from src.load.loader import loader

def main():
    # Bước 1: Setup logger
    logger = setup_logger()
    logger.info("Pipeline started")

    # Bước 2: Extract
    logger.info("Extracting...")
    df_products = pd.DataFrame(api_extractor("https://fakestoreapi.com/products"))
    df_orders = csv_extractor("orders.csv")
    df_customers = db_extractor()

    # Bước 3: Transform
    logger.info("Transforming...")
    df_final, daily_summary, category_summary = transform(df_orders, df_products, df_customers)

    # Bước 4: Load
    logger.info("Loading...")
    loader(df_final, daily_summary, category_summary)

    logger.info("Pipeline finished!")

if __name__ == "__main__":
    main()