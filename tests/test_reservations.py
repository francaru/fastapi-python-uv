from uuid import uuid4

from fastapi.testclient import TestClient


def _new_sku() -> str:
    return f"sku-{uuid4().hex[:10]}"


def _create_product_with_stock(client: TestClient, stock: int = 10) -> str:
    sku = _new_sku()
    create_product_response = client.post(
        "/products",
        json={
            "external_ref": f"ext-{uuid4().hex[:8]}",
            "sku": sku,
            "name": "Reservation Product",
        },
    )
    assert create_product_response.status_code == 201

    adjust_response = client.post(
        f"/products/{sku}/stock-adjustments",
        json={"delta": stock, "reason": "stock for reservation tests"},
    )
    assert adjust_response.status_code == 201

    return sku


def _create_reservation(client: TestClient) -> str:
    sku = _create_product_with_stock(client)
    response = client.post(
        "/reservations",
        json={"product_sku": sku, "quantity": 1, "ttl_seconds": 600},
    )
    assert response.status_code == 201

    return response.json()["id"]


def test_reservations_get_returns_200(client: TestClient) -> None:
    response = client.get("/reservations")

    assert response.status_code == 200


def test_reservations_post_returns_201(client: TestClient) -> None:
    sku = _create_product_with_stock(client)

    response = client.post(
        "/reservations",
        json={"product_sku": sku, "quantity": 1, "ttl_seconds": 600},
    )

    assert response.status_code == 201


def test_reservations_post_returns_409_for_insufficient_stock(client: TestClient) -> None:
    sku = _create_product_with_stock(client, stock=1)

    first = client.post(
        "/reservations",
        json={"product_sku": sku, "quantity": 1, "ttl_seconds": 600},
    )
    second = client.post(
        "/reservations",
        json={"product_sku": sku, "quantity": 1, "ttl_seconds": 600},
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_reservations_reservation_id_get_returns_404_for_missing_id(client: TestClient) -> None:
    response = client.get(f"/reservations/{uuid4()}")

    assert response.status_code == 404


def test_reservations_reservation_id_confirm_post_returns_200(client: TestClient) -> None:
    reservation_id = _create_reservation(client)

    response = client.post(f"/reservations/{reservation_id}/confirm")

    assert response.status_code == 200


def test_reservations_reservation_id_release_post_returns_200(client: TestClient) -> None:
    reservation_id = _create_reservation(client)

    response = client.post(f"/reservations/{reservation_id}/release")

    assert response.status_code == 200


def test_reservations_reservation_id_confirm_post_returns_409_for_expired_reservation(
    client: TestClient,
) -> None:
    sku = _create_product_with_stock(client, stock=1)
    create_response = client.post(
        "/reservations",
        json={"product_sku": sku, "quantity": 1, "ttl_seconds": 0},
    )
    assert create_response.status_code == 201

    reservation_id = create_response.json()["id"]
    confirm_response = client.post(f"/reservations/{reservation_id}/confirm")

    assert confirm_response.status_code == 409
