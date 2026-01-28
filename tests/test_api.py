import uuid

def test_tenant_creation(client):
    response = client.post("/api/v1/tenants", json={"name": "Test Tenant"})
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Tenant"
    assert "id" in data
    return data["id"]

def test_invoice_creation(client):
    tenant_id = test_tenant_creation(client)
    response = client.post(
        f"/api/v1/tenants/{tenant_id}/invoices",
        json={"amount": 100.50, "currency": "USD", "description": "Test Invoice"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["amount"] == 100.50
    assert data["tenant_id"] == tenant_id

def test_idempotent_import(client):
    tenant_id = test_tenant_creation(client)
    payload = {
        "transactions": [
            {"amount": 100.50, "currency": "USD", "posted_at": "2023-01-01T12:00:00Z", "description": "Test Tx"}
        ]
    }
    key = str(uuid.uuid4())
    
    # First call
    resp1 = client.post(
        f"/api/v1/tenants/{tenant_id}/bank-transactions/import",
        json=payload,
        headers={"idempotency-key": key}
    )
    assert resp1.status_code == 200
    txs1 = resp1.json()
    assert len(txs1) == 1
    
    # Second call (same key, same payload)
    resp2 = client.post(
        f"/api/v1/tenants/{tenant_id}/bank-transactions/import",
        json=payload,
        headers={"idempotency-key": key}
    )
    assert resp2.status_code == 200
    txs2 = resp2.json()
    
    # Should be identical response body
    assert txs1 == txs2
    
    # Third call (reuse key, different payload)
    resp3 = client.post(
        f"/api/v1/tenants/{tenant_id}/bank-transactions/import",
        json={"transactions": []}, # Empty payload
        headers={"idempotency-key": key}
    )
    assert resp3.status_code == 409

def test_reconciliation_logic(client):
    tenant_id = test_tenant_creation(client)
    
    # Create Invoice
    client.post(
        f"/api/v1/tenants/{tenant_id}/invoices",
        json={"amount": 500.00, "description": "Consulting Services", "invoice_date": "2023-05-01T00:00:00Z"}
    )
    
    # Create Matching Transaction
    client.post(
        f"/api/v1/tenants/{tenant_id}/bank-transactions/import",
        json={"transactions": [{
            "amount": 500.00, 
            "description": "Payment for Consulting", 
            "posted_at": "2023-05-02T10:00:00Z"
        }]}
    )
    
    # Run Reconcile
    resp = client.post(f"/api/v1/tenants/{tenant_id}/reconcile")
    assert resp.status_code == 200
    matches = resp.json()
    assert len(matches) >= 1
    assert matches[0]["score"] >= 50 # Exact amount + date + desc


