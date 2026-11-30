import os
from urllib.parse import quote
from typing import Optional

import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))


def make_request(method: str, endpoint: str, **kwargs):
    """Send an HTTP request to the e-commerce backend."""

    url = f"{BACKEND_URL}{endpoint}"

    try:
        response = requests.request(
            method=method,
            url=url,
            timeout=REQUEST_TIMEOUT,
            **kwargs
        )

        response.raise_for_status()

        if response.content:
            return response.json()

        return {"message": "Operation completed successfully"}

    except requests.exceptions.Timeout:
        return {"error": "Backend request timed out"}

    except requests.exceptions.ConnectionError:
        return {"error": "Could not connect to the backend"}

    except requests.exceptions.HTTPError as error:
        return {
            "error": "Backend returned an HTTP error",
            "details": str(error),
            "response": response.text
        }

    except requests.exceptions.RequestException as error:
        return {
            "error": "Request failed",
            "details": str(error)
        }

# 01 - GET /categories
def list_categories():
    """
    Retrieve all product categories from the backend
    """
    return make_request("GET", "/categories")

# 02 - GET /products
def search_products(
        keyword: str = "",
        category_id: Optional[int] = None,
        in_stock_only: bool = False
):
    """
    Search products by keyword, category, and stock availability.
    """

    params = {
        "search": keyword,
        "in_stock_only": in_stock_only
    }

    if category_id is not None:
        params["category_id"] =  category_id

    return make_request("GET", "/products", params=params)

# 03 - GET /products/{product_id}
def get_product_details(product_id: int):
    """
    Retrieve detailed information about a specific product.
    """
    return make_request("GET", f"/products/{product_id}")

# 04 - GET /cart/{customer_name}
def get_customer_cart(customer_name: str):
    """
    Retrieve the shopping cart of a specific customer.
    """
    safe_customer_name = quote(customer_name, safe="")

    return make_request("GET", f"/cart/{safe_customer_name}")

# 05 - POST /cart/items
def add_item_to_cart(
        customer_name: str,
        product_id: int,
        quantity: int = 1
):
    """
     Add a product to the customer's shopping cart.
    """
    payload = {
       "customer_name": customer_name,
       "product_id": product_id,
       "quantity": quantity
    }

    return make_request("POST", "/cart/items", json=payload)

# 06 - DELETE /cart/items/{item_id}
def remove_cart_item(item_id: int):
    """
    Remove a specific item from the customer's cart.
    """
    return make_request("DELETE", f"/cart/items/{item_id}")

# 07 - DELETE /cart/{customer_name}
def clear_customer_cart(customer_name: str):
    """
    Remove all items from a customer's shopping cart.
    """
    
    safe_customer_name = quote(customer_name, safe="")

    return make_request("DELETE", f"/cart/{safe_customer_name}")

# 08 - POST /orders/checkout
def checkout_cart(
        customer_name: str,
        shipping_address: str
):
    """
    Complete the customer's order using the current cart.
    """
    payload = {
        "customer_name": customer_name
    }

    result = make_request("POST", "/orders/checkout", json=payload)

    if "error" not in result:
        result["shipping_address"] = shipping_address

    return result

# 09 - GET /orders/{order_id}
def track_order(order_id: int):
    """
     Retrieve the details and status of a specific order.
    """
    return make_request("GET", f"/orders/{order_id}")

# 10 - PUT /orders/{order_id}/cancel
def cancel_order(order_id: int):
    """
    Cancel a specific order and restore its products to stock.
    """
    return make_request("PUT", f"/orders/{order_id}/cancel")