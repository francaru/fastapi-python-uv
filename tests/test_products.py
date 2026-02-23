from uuid import uuid4

from fastapi.testclient import TestClient


def _new_sku() -> str:
    return f"sku-{uuid4().hex[:10]}"


def _create_product(client: TestClient, sku: str | None = None) -> str:
    product_sku = sku or _new_sku()
    response = client.post(
        "/products",
        json={
            "external_ref": f"ext-{uuid4().hex[:8]}",
            "sku": product_sku,
            "name": "Test Product",
        },
    )
    assert response.status_code == 201
    return product_sku


def _add_stock(client: TestClient, sku: str, delta: int = 10) -> None:
    response = client.post(
        f"/products/{sku}/stock-adjustments",
        json={"delta": delta, "reason": "test stock"},
    )
    assert response.status_code == 201


def test_products_get_returns_200(client: TestClient) -> None:
    response = client.get("/products")

    assert response.status_code == 200


def test_products_product_sku_get_returns_404_for_missing_product(client: TestClient) -> None:
    response = client.get(f"/products/{_new_sku()}")

    assert response.status_code == 404


def test_products_post_returns_201(client: TestClient) -> None:
    response = client.post(
        "/products",
        json={
            "external_ref": f"ext-{uuid4().hex[:8]}",
            "sku": _new_sku(),
            "name": "Created Product",
        },
    )

    assert response.status_code == 201


def test_products_post_returns_409_for_duplicate_sku(client: TestClient) -> None:
    sku = _new_sku()
    payload = {
        "external_ref": f"ext-{uuid4().hex[:8]}",
        "sku": sku,
        "name": "Duplicate SKU",
    }

    first = client.post("/products", json=payload)
    second = client.post("/products", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409


def test_products_product_sku_barcodes_post_returns_201(client: TestClient) -> None:
    sku = _create_product(client)

    response = client.post(
        f"/products/{sku}/barcodes",
        json={"code": f"code-{uuid4().hex[:12]}", "type": "ean"},
    )

    assert response.status_code == 201


def test_products_product_sku_barcodes_post_returns_409_for_duplicate_barcode(
    client: TestClient,
) -> None:
    sku = _create_product(client)
    barcode_payload = {"code": f"code-{uuid4().hex[:12]}", "type": "ean"}

    first = client.post(f"/products/{sku}/barcodes", json=barcode_payload)
    second = client.post(f"/products/{sku}/barcodes", json=barcode_payload)

    assert first.status_code == 201
    assert second.status_code == 409


def test_products_product_sku_stock_adjustments_get_returns_200(client: TestClient) -> None:
    sku = _create_product(client)

    response = client.get(f"/products/{sku}/stock-adjustments")

    assert response.status_code == 200


def test_products_product_sku_stock_adjustments_post_returns_201(client: TestClient) -> None:
    sku = _create_product(client)

    response = client.post(
        f"/products/{sku}/stock-adjustments",
        json={"delta": 10, "reason": "initial stock"},
    )

    assert response.status_code == 201


def test_products_product_sku_stock_adjustments_post_returns_409_for_insufficient_stock(
    client: TestClient,
) -> None:
    sku = _create_product(client)
    _add_stock(client, sku, delta=1)

    response = client.post(
        f"/products/{sku}/stock-adjustments",
        json={"delta": -2, "reason": "oversell adjustment"},
    )

    assert response.status_code == 409
