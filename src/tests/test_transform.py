import pandas as pd
import pytest
from src.transform.transformer import transform

def test_dropna():
    # Tạo data giả có 1 dòng thiếu customer_id
    df_orders = pd.DataFrame({
        "order_id":    [1, 2],
        "customer_id": [1.0, None],  # ← dòng 2 thiếu customer_id
        "product_id":  [1.0, 2.0],
        "quantity":    [2, 3],
        "order_date":  ["2024-01-01", "2024-01-02"],
        "status":      ["pending", "completed"]
    })
    df_products = pd.DataFrame({
        "id": [1, 2], "title": ["A", "B"],
        "price": [10.0, 20.0], "category": ["cat1", "cat2"]
    })
    df_customers = pd.DataFrame({
        "customer_id": [1], "name": ["Alice"],
        "email": ["a@a.com"], "city": ["HN"],
        "registration_date": ["2023-01-01"]
    })

    df_final, _, _ = transform(df_orders, df_products, df_customers)
    assert len(df_final) == 1  # Chỉ còn 1 dòng hợp lệ

def test_quantity():
    df_orders = pd.DataFrame({
        "order_id":    [1, 2, 3],
        "customer_id": [1.0, 1.0, 1.0],
        "product_id":  [1.0, 1.0, 1.0],
        "quantity":    [2, 0, -1],  # ← dòng 2 và 3 không hợp lệ
        "order_date":  ["2024-01-01", "2024-01-02", "2024-01-03"],
        "status":      ["pending", "pending", "pending"]
    })
    df_products = pd.DataFrame({
        "id": [1], "title": ["A"],
        "price": [10.0], "category": ["cat1"]
    })
    df_customers = pd.DataFrame({
        "customer_id": [1], "name": ["Alice"],
        "email": ["a@a.com"], "city": ["HN"],
        "registration_date": ["2023-01-01"]
    })

    df_final, _, _ = transform(df_orders, df_products, df_customers)
    assert len(df_final) == 1  # Chỉ còn 1 dòng có quantity > 0


def test_total_amount():
    df_orders = pd.DataFrame({
        "order_id": [1, 2, 3],
        "customer_id": [1.0, 1.0, 1.0],
        "product_id": [1.0, 1.0, 1.0],
        "quantity": [2, 3, 1],
        "order_date": ["2023-01-01", "2023-01-02", "2023-01-03"],
        "status": ["pending", "pending", "pending"]
    })
    df_products = pd.DataFrame({
        "id": [1], "title": ["A"],
        "price": [10.0], "category": ["cat1"]
    })
    df_customers = pd.DataFrame({
        "customer_id": [1], "name": ["Alice"],
        "email": ["a@a.com"], "city": ["HN"],
        "registration_date": ["2023-01-01"]
    })
    df_final, _, _ = transform(df_orders, df_products, df_customers)

    assert "total_amount" in df_final.columns
    assert df_final["total_amount"].iloc[0] == 2 * 10.0  # quantity × price


def test_order_date():
    df_orders = pd.DataFrame({
        "order_id":    [1, 2],
        "customer_id": [1.0, 1.0],
        "product_id":  [1.0, 1.0],
        "quantity":    [2, 3],
        "order_date":  ["2024-01-01", "2099-01-01"],  # ← dòng 2 là ngày tương lai
        "status":      ["pending", "pending"]
    })
    df_products = pd.DataFrame({
        "id": [1], "title": ["A"],
        "price": [10.0], "category": ["cat1"]
    })
    df_customers = pd.DataFrame({
        "customer_id": [1], "name": ["Alice"],
        "email": ["a@a.com"], "city": ["HN"],
        "registration_date": ["2023-01-01"]
    })

    df_final, _, _ = transform(df_orders, df_products, df_customers)
    assert len(df_final) == 1  # Chỉ còn 1 dòng, dòng 2099 bị loại

def test_status_lowercase():
    df_orders = pd.DataFrame({
        "order_id":    [1, 2],
        "customer_id": [1.0, 1.0],
        "product_id":  [1.0, 1.0],
        "quantity":    [2, 3],
        "order_date":  ["2024-01-01", "2099-01-01"],  # ← dòng 2 là ngày tương lai
        "status":      ["Pending", " COMPLETED "]
    })
    df_products = pd.DataFrame({
        "id": [1], "title": ["A"],
        "price": [10.0], "category": ["cat1"]
    })
    df_customers = pd.DataFrame({
        "customer_id": [1], "name": ["Alice"],
        "email": ["a@a.com"], "city": ["HN"],
        "registration_date": ["2023-01-01"]
    })

    df_final, _, _ = transform(df_orders, df_products, df_customers)
    assert df_final["status"].iloc[0] == "pending"  # Chỉ còn 1 dòng, dòng 2099 bị loại