from fastapi.testclient import TestClient
from app.main import app

from .conftest import TestingSessionLocal
from app.models.menu_item import MenuItem

from app.core.limiter import limiter

def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to FoodHub API"
    }


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy"
    }


def test_get_profile_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_invalid_login(client):
    response = client.post(
        "/auth/login",
        data={
            "username": "wrong@example.com",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 401

def test_register_customer(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Test Customer",
            "email": "test@example.com",
            "password": "Test@12345",
            "phone_number": "9876543210"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"

def test_successful_login(client):
    response = client.post(
        "/auth/login",
        data={
            "username": "test@example.com",
            "password": "Test@12345"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_rate_limit(client, registered_customer):
    limiter.enabled = True

    try:
        for attempt in range(5):
            response = client.post(
                "/auth/login",
                data={
                    "username": registered_customer["email"],
                    "password": registered_customer["password"]
                }
            )

            assert response.status_code == 200

        response = client.post(
            "/auth/login",
            data={
                "username": registered_customer["email"],
                "password": registered_customer["password"]
            }
        )

        assert response.status_code == 429

    finally:
        limiter.enabled = False

def test_get_profile_with_token(client):
    login_response = client.post(
        "/auth/login",
        data={
            "username": "test@example.com",
            "password": "Test@12345"
        }
    )

    token=login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"

def test_customer_cannot_access_admin_dashboard(client):

    login_response = client.post(
        "/auth/login",
        data={
            "username": "test@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/admin/dashboard",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403

    
def test_admin_can_access_dashboard(client, admin_customer):
    login_response = client.post("/auth/login", data={
        "username": admin_customer["email"],
        "password": admin_customer["password"]
    })

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = client.get(
        "/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    
def test_get_menu_items(client):
    response = client.get("/menu-items")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_search_menu_items(client, menu_data):
    response = client.get("/menu-items?search=chicken")

    assert response.status_code == 200

    items = response.json()

    assert len(items) == 2
    assert all("chicken" in item["name"].lower() for item in items)

def test_menu_pagination(client, menu_data):
    response = client.get("/menu-items?skip=0&limit=2")

    assert response.status_code == 200

    items = response.json()

    assert len(items) == 2

def test_filter_menu_by_category(client, menu_data):
    response = client.get(
        f"/menu-items?category_id={menu_data["category_id"]}"
    )

    assert response.status_code == 200

    items = response.json()

    assert len(items) == 3
    assert all(
        item["category_id"] == menu_data["category_id"]
        for item in items
    )

def test_unavailable_items_not_returned(client):
    response = client.get("/menu-items")

    assert response.status_code == 200

    items=response.json()
    assert all(item["available"]==True for item in items)

def test_admin_can_create_menu_item(client, admin_customer, menu_data):
    login_response = client.post("/auth/login", data={
        "username": admin_customer["email"],
        "password": admin_customer["password"]
    })

    token = login_response.json()["access_token"]

    response = client.post(
        "/admin/menu-items",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Paneer Biryani",
            "description": "Delicious paneer biryani",
            "price": 220,
            "category_id": menu_data["category_id"]
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Paneer Biryani"
    assert float(response.json()["price"]) == 220

def test_customer_cannot_create_menu_item(client, registered_customer, menu_data):
    login_response = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })

    token = login_response.json()["access_token"]

    response = client.post(
        "/admin/menu-items",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Paneer Biryani",
            "description": "Test item",
            "price": 220,
            "category_id": menu_data["category_id"]
        }
    )

    assert response.status_code == 403

def test_admin_can_update_menu_item(client, admin_customer, menu_data):
    db = TestingSessionLocal()

    item = db.query(MenuItem).filter(
        MenuItem.category_id == menu_data["category_id"]
    ).first()

    item_id = item.item_id
    db.close()

    login_response = client.post("/auth/login", data={
        "username": admin_customer["email"],
        "password": admin_customer["password"]
    })

    token = login_response.json()["access_token"]

    response = client.patch(
        f"/admin/menu-items/{item_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"price": 300}
    )

    assert response.status_code == 200
    assert float(response.json()["price"]) == 300

def test_customer_cannot_update_menu_item(client, registered_customer, menu_data):
    db = TestingSessionLocal()

    item = db.query(MenuItem).filter(
        MenuItem.category_id == menu_data["category_id"]
    ).first()

    item_id = item.item_id
    db.close()

    login_response = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })

    token = login_response.json()["access_token"]

    response = client.patch(
        f"/admin/menu-items/{item_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"price": 300}
    )

    assert response.status_code == 403

def test_admin_can_delete_menu_item(client, admin_customer, menu_data):
    db = TestingSessionLocal()

    item = db.query(MenuItem).filter(
        MenuItem.category_id == menu_data["category_id"]
    ).first()

    item_id = item.item_id
    db.close()

    login_response = client.post("/auth/login", data={
        "username": admin_customer["email"],
        "password": admin_customer["password"]
    })

    token = login_response.json()["access_token"]

    response = client.delete(
        f"/admin/menu-items/{item_id}",
        headers={"Authorization": f"Bearer {token}"}
        
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Menu item deleted successfully"
def test_customer_cannot_delete_menu_item(client, registered_customer, menu_data):
    db = TestingSessionLocal()

    item = db.query(MenuItem).filter(
        MenuItem.category_id == menu_data["category_id"]
    ).first()

    item_id = item.item_id
    db.close()

    login_response = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })

    token = login_response.json()["access_token"]

    response = client.delete(
        f"/admin/menu-items/{item_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403

def test_customer_can_add_item_to_cart(client, registered_customer, menu_data):
    login_response = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })

    token = login_response.json()["access_token"]

    response = client.post(
        "/cart/items",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "item_id": menu_data["item_id"],
            "quantity": 2
        }
    )

    assert response.status_code == 201
    assert response.json()["message"] == "Item added to cart successfully"
    assert response.json()["quantity"] == 2

def test_customer_can_view_cart(client, registered_customer, menu_data):
    login_response = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    token = login_response.json()["access_token"]

    client.post(
        "/cart/items",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "item_id": menu_data["item_id"],
            "quantity": 2
        }
    )

    response = client.get(
        "/cart/items",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert len(response.json()["items"]) == 1
    assert response.json()["items"][0]["quantity"] == 2

def test_customer_can_update_cart_quantity(client, registered_customer, menu_data):
    login_response = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    add_response = client.post(
        "/cart/items",
        headers=headers,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    cart_item_id = add_response.json()["cart_item_id"]

    response = client.patch(
        f"/cart/items/{cart_item_id}",
        headers=headers,
        json={"quantity": 5}
    )

    assert response.status_code == 200
    assert response.json()["quantity"] == 5

def test_customer_can_remove_cart_item(client, registered_customer, menu_data):
    login_response = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    add_response = client.post(
        "/cart/items",
        headers=headers,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    cart_item_id = add_response.json()["cart_item_id"]

    response = client.delete(
        f"/cart/items/{cart_item_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Cart item removed successfully"

    cart_response = client.get("/cart/items", headers=headers)
    assert len(cart_response.json()["items"]) == 0

def test_customer_cannot_update_another_customers_cart(
    client, registered_customer, menu_data
):
    # Customer A login
    login_a = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    token_a = login_a.json()["access_token"]

    # Customer A adds an item
    add_response = client.post(
        "/cart/items",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )
    cart_item_id = add_response.json()["cart_item_id"]

    # Create and login Customer B
    register_b = client.post("/auth/register", json={
        "name": "Customer B",
        "email": "customer_b@example.com",
        "password": "CustomerB@123",
        "phone_number": "9876543213"
    })
    assert register_b.status_code in (200, 201)

    login_b = client.post("/auth/login", data={
        "username": "customer_b@example.com",
        "password": "CustomerB@123"
    })
    token_b = login_b.json()["access_token"]

    # Customer B attempts to update Customer A's item
    response = client.patch(
        f"/cart/items/{cart_item_id}",
        headers={"Authorization": f"Bearer {token_b}"},
        json={"quantity": 5}
    )

    assert response.status_code == 404
def test_customer_can_checkout(client, registered_customer, menu_data):
    login_response = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Add item to cart
    client.post(
        "/cart/items",
        headers=headers,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    # Checkout
    response = client.post(
        "/orders/checkout",
        headers=headers,
        json={
    "recipient_name": "Test Customer",
    "recipient_phone": "9876543212",
    "delivery_address": "Test Street",
    "city": "Hyderabad",
    "state": "Telangana",
    "pincode": "500001"
}
    )
    assert response.status_code == 200
    assert float(response.json()["total_amount"]) == 500.0
    assert response.json()["status"] == "pending"

    # Verify cart is cleared
    cart_response = client.get("/cart/items", headers=headers)
    assert len(cart_response.json()["items"]) == 0


def test_customer_can_view_order_history(client, registered_customer, menu_data):
    login_response = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/cart/items",
        headers=headers,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    client.post(
        "/orders/checkout",
        headers=headers,
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        }
    )

    response = client.get("/orders/my", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert float(response.json()[0]["total_amount"]) == 500.0
def test_customer_can_cancel_pending_order(
    client, registered_customer, menu_data
):
    login_response = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/cart/items",
        headers=headers,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    checkout_response = client.post(
        "/orders/checkout",
        headers=headers,
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        }
    )

    order_id = checkout_response.json()["order_id"]

    response = client.patch(
        f"/orders/{order_id}/cancel",
        headers=headers
    )

    assert response.status_code == 200

def test_customer_cannot_cancel_confirmed_order(
    client, registered_customer, menu_data, admin_customer
):
    # Customer login
    customer_login = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    customer_token = customer_login.json()["access_token"]
    customer_headers = {"Authorization": f"Bearer {customer_token}"}

    # Add item and checkout
    client.post(
        "/cart/items",
        headers=customer_headers,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    checkout = client.post(
        "/orders/checkout",
        headers=customer_headers,
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        }
    )
    order_id = checkout.json()["order_id"]

    # Admin login
    admin_login = client.post("/auth/login", data={
        "username": admin_customer["email"],
        "password": admin_customer["password"]
    })
    admin_token = admin_login.json()["access_token"]

    # Admin confirms order
    confirm_response = client.patch(
        f"/admin/orders/{order_id}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "confirmed"}
    )
    assert confirm_response.status_code == 200

    # Customer attempts cancellation
    response = client.patch(
        f"/orders/{order_id}/cancel",
        headers=customer_headers
    )

    assert response.status_code == 400

def test_customer_can_only_view_own_orders(
    client, registered_customer, menu_data
):
    # Customer A login
    login_a = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    token_a = login_a.json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # Customer A creates an order
    client.post(
        "/cart/items",
        headers=headers_a,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    client.post(
        "/orders/checkout",
        headers=headers_a,
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        }
    )

    # Customer B registers and logs in
    client.post("/auth/register", json={
        "name": "Customer B",
        "email": "customer_b@example.com",
        "password": "CustomerB@123",
        "phone_number": "9876543213"
    })

    login_b = client.post("/auth/login", data={
        "username": "customer_b@example.com",
        "password": "CustomerB@123"
    })
    token_b = login_b.json()["access_token"]

    # Customer B checks their own order history
    response = client.get(
        "/orders/my",
        headers={"Authorization": f"Bearer {token_b}"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 0

def test_admin_can_view_all_orders(
    client, registered_customer, admin_customer, menu_data
):
    # Customer login
    customer_login = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    customer_token = customer_login.json()["access_token"]

    headers = {"Authorization": f"Bearer {customer_token}"}

    # Customer creates an order
    client.post(
        "/cart/items",
        headers=headers,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    client.post(
        "/orders/checkout",
        headers=headers,
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        }
    )

    # Admin login
    admin_login = client.post("/auth/login", data={
        "username": admin_customer["email"],
        "password": admin_customer["password"]
    })
    admin_token = admin_login.json()["access_token"]

    response = client.get(
        "/admin/orders",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) >= 1

def test_customer_cannot_view_all_orders(
    client, registered_customer
):
    login_response = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })

    token = login_response.json()["access_token"]

    response = client.get(
        "/admin/orders",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403

def test_admin_can_confirm_order(
    client, registered_customer, admin_customer, menu_data
):
    customer_login = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    customer_token = customer_login.json()["access_token"]
    customer_headers = {"Authorization": f"Bearer {customer_token}"}

    client.post(
        "/cart/items",
        headers=customer_headers,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    checkout = client.post(
        "/orders/checkout",
        headers=customer_headers,
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        }
    )
    order_id = checkout.json()["order_id"]

    admin_login = client.post("/auth/login", data={
        "username": admin_customer["email"],
        "password": admin_customer["password"]
    })
    admin_token = admin_login.json()["access_token"]

    response = client.patch(
        f"/admin/orders/{order_id}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "confirmed"}
    )

    assert response.status_code == 200

def test_admin_cannot_skip_order_status(
    client, registered_customer, admin_customer, menu_data
):
    customer_login = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    customer_token = customer_login.json()["access_token"]
    customer_headers = {"Authorization": f"Bearer {customer_token}"}

    client.post(
        "/cart/items",
        headers=customer_headers,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    checkout = client.post(
        "/orders/checkout",
        headers=customer_headers,
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        }
    )
    order_id = checkout.json()["order_id"]

    admin_login = client.post("/auth/login", data={
        "username": admin_customer["email"],
        "password": admin_customer["password"]
    })
    admin_token = admin_login.json()["access_token"]

    response = client.patch(
        f"/admin/orders/{order_id}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "delivered"}
    )

    assert response.status_code == 400

def test_admin_can_assign_delivery(
    client, registered_customer, admin_customer, menu_data
):
    # Customer login
    customer_login = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    customer_token = customer_login.json()["access_token"]
    customer_headers = {"Authorization": f"Bearer {customer_token}"}

    # Add item and checkout
    client.post(
        "/cart/items",
        headers=customer_headers,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    checkout = client.post(
        "/orders/checkout",
        headers=customer_headers,
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        }
    )
    order_id = checkout.json()["order_id"]

    # Admin login
    admin_login = client.post("/auth/login", data={
        "username": admin_customer["email"],
        "password": admin_customer["password"]
    })
    admin_token = admin_login.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # Confirm order
    confirm = client.patch(
        f"/admin/orders/{order_id}/status",
        headers=admin_headers,
        json={"status": "confirmed"}
    )
    assert confirm.status_code == 200

    # Assign delivery
    response = client.post(
        f"/admin/deliveries/assign/{order_id}",
        headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["order_id"] == order_id
    assert response.json()["status"] == "assigned"

def test_admin_can_update_delivery_status(
    client, registered_customer, admin_customer, menu_data
):
    # Customer login
    customer_login = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    customer_token = customer_login.json()["access_token"]
    customer_headers = {"Authorization": f"Bearer {customer_token}"}

    # Create order
    client.post(
        "/cart/items",
        headers=customer_headers,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    checkout = client.post(
        "/orders/checkout",
        headers=customer_headers,
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        }
    )
    order_id = checkout.json()["order_id"]

    # Admin login
    admin_login = client.post("/auth/login", data={
        "username": admin_customer["email"],
        "password": admin_customer["password"]
    })
    admin_token = admin_login.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # Confirm order
    client.patch(
        f"/admin/orders/{order_id}/status",
        headers=admin_headers,
        json={"status": "confirmed"}
    )

    # Assign delivery
    assign_response = client.post(
        f"/admin/deliveries/assign/{order_id}",
        headers=admin_headers
    )
    delivery_id = assign_response.json()["delivery_id"]

    # Update delivery status
    response = client.patch(
        f"/admin/deliveries/{delivery_id}",
        headers=admin_headers,
        json={"status": "picked_up"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "picked_up"

def test_admin_cannot_skip_delivery_status(client, registered_customer, menu_data, admin_customer):
    customer_login = client.post(
    "/auth/login",
    data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    }
)
    customer_token = customer_login.json()["access_token"]
    customer_headers = {"Authorization": f"Bearer {customer_token}"}

    client.post(
        "/cart/items",
        json={"item_id": menu_data["item_id"], "quantity": 1},
        headers=customer_headers
    )

    checkout = client.post(
        "/orders/checkout",
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        },
        headers=customer_headers
    )
    order_id = checkout.json()["order_id"]

    admin_login = client.post("/auth/login",
    data={
        "username": admin_customer["email"],
        "password": admin_customer["password"]
    }
)
    admin_headers = {
        "Authorization": f"Bearer {admin_login.json()['access_token']}"
    }

    client.patch(
        f"/admin/orders/{order_id}/status",
        json={"status": "confirmed"},
        headers=admin_headers
    )

    delivery = client.post(
        f"/admin/deliveries/assign/{order_id}",
        headers=admin_headers
    )
    delivery_id = delivery.json()["delivery_id"]

    response = client.patch(
        f"/admin/deliveries/{delivery_id}",
        json={"status": "delivered"},
        headers=admin_headers
    )

    assert response.status_code == 400

def test_delivery_status_syncs_order_status(
    client, registered_customer, menu_data, admin_customer
):
    customer_login = client.post(
        "/auth/login",
        data={
            "username": registered_customer["email"],
            "password": registered_customer["password"]
        }
    )
    customer_token = customer_login.json()["access_token"]
    customer_headers = {"Authorization": f"Bearer {customer_token}"}

    client.post(
        "/cart/items",
        json={"item_id": menu_data["item_id"], "quantity": 1},
        headers=customer_headers
    )

    checkout = client.post(
        "/orders/checkout",
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        },
        headers=customer_headers
    )
    order_id = checkout.json()["order_id"]

    admin_login = client.post(
        "/auth/login",
        data={
            "username": admin_customer["email"],
            "password": admin_customer["password"]
        }
    )
    admin_headers = {
        "Authorization": f"Bearer {admin_login.json()['access_token']}"
    }

    client.patch(
        f"/admin/orders/{order_id}/status",
        json={"status": "confirmed"},
        headers=admin_headers
    )

    delivery = client.post(
        f"/admin/deliveries/assign/{order_id}",
        headers=admin_headers
    )
    delivery_id = delivery.json()["delivery_id"]

    client.patch(
        f"/admin/deliveries/{delivery_id}",
        json={"status": "picked_up"},
        headers=admin_headers
    )

    response = client.patch(
        f"/admin/deliveries/{delivery_id}",
        json={"status": "out_for_delivery"},
        headers=admin_headers
    )
    assert response.status_code == 200

    orders = client.get("/orders/my", headers=customer_headers)
    assert orders.status_code == 200
    assert orders.json()[0]["status"] == "out_for_delivery"

    new_response = client.patch(
            f"/admin/deliveries/{delivery_id}",
            json={"status": "delivered"},
            headers=admin_headers
        )
    assert new_response.status_code == 200
    
    orders = client.get("/orders/my", headers=customer_headers)
    assert orders.status_code == 200
    assert orders.json()[0]["status"] == "delivered"


def test_customer_can_only_view_own_orders_using_orderid(
    client, registered_customer, menu_data
):
    # Customer A login
    login_a = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    token_a = login_a.json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # Customer A creates an order
    client.post(
        "/cart/items",
        headers=headers_a,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    order_response=client.post(
        "/orders/checkout",
        headers=headers_a,
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        }
    )
    order_id=order_response.json()["order_id"]

    # Customer A checks their own order using order id
    response = client.get(
        f"/orders/{order_id}",
        headers={"Authorization": f"Bearer {token_a}"}
    )

    assert response.status_code == 200
    assert response.json()["order_id"] == order_id
    assert response.json()["status"] == "pending"

def test_customer_cannot_view_others_orders_using_orderid(
    client, registered_customer, menu_data
):
    # Customer A login
    login_a = client.post("/auth/login", data={
        "username": registered_customer["email"],
        "password": registered_customer["password"]
    })
    token_a = login_a.json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # Customer A creates an order
    client.post(
        "/cart/items",
        headers=headers_a,
        json={"item_id": menu_data["item_id"], "quantity": 2}
    )

    order_response=client.post(
        "/orders/checkout",
        headers=headers_a,
        json={
            "recipient_name": "Test Customer",
            "recipient_phone": "9876543212",
            "delivery_address": "Test Street",
            "city": "Hyderabad",
            "state": "Telangana",
            "pincode": "500001"
        }
    )
    order_id=order_response.json()["order_id"]
    
    # Customer B registers and logs in
    client.post("/auth/register", json={
        "name": "Customer B",
        "email": "customer_b@example.com",
        "password": "CustomerB@123",
        "phone_number": "9876543213"
    })

    login_b = client.post("/auth/login", data={
        "username": "customer_b@example.com",
        "password": "CustomerB@123"
    })
    token_b = login_b.json()["access_token"]

    # Customer B cannot access customer A orders
    response = client.get(
        f"/orders/{order_id}",
        headers={"Authorization": f"Bearer {token_b}"}
    )

    assert response.status_code == 404
    