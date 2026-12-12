PROVIDERS = [
    {
        "id": "dataforge",
        "name": "DataForge Analytics",
        "description": "Six-month historical financial market dataset, CSV delivery and schema documentation.",
        "category": "Financial data",
        "price": 4.50,
        "rating": 4.8,
        "identity": "did:ethr:sepolia:0xDATAFORGE",
        "credential": {"issuer": "Neural Ninjas Demo Issuer", "type": "DataProviderCredential", "valid": True, "revoked": False, "credential_id": "vc-dataforge-001"},
        "allowlisted": True,
        "delivery": {"name": "market_dataset.csv", "format": "CSV", "sample": "date,symbol,close\n2026-06-01,DEMO,102.4"},
    },
    {
        "id": "quantleaf",
        "name": "QuantLeaf Research",
        "description": "Curated financial indicators and cleaned historical market data bundle.",
        "category": "Financial data",
        "price": 7.25,
        "rating": 4.9,
        "identity": "did:ethr:sepolia:0xQUANTLEAF",
        "credential": {"issuer": "Neural Ninjas Demo Issuer", "type": "DataProviderCredential", "valid": True, "revoked": False, "credential_id": "vc-quantleaf-001"},
        "allowlisted": True,
        "delivery": {"name": "indicators_bundle.zip", "format": "ZIP", "sample": "Demo bundle manifest"},
    },
    {
        "id": "unknown-labs",
        "name": "Unknown Labs",
        "description": "Low-cost financial data feed with limited provenance information.",
        "category": "Financial data",
        "price": 2.00,
        "rating": 3.2,
        "identity": "did:example:unverified-provider",
        "credential": {"issuer": "Unknown", "type": "DataProviderCredential", "valid": False, "revoked": False, "credential_id": "vc-unknown-001"},
        "allowlisted": False,
        "delivery": {"name": "unknown.csv", "format": "CSV", "sample": "Unverified demo content"},
    },
]

def get_provider(pid):
    return next((p for p in PROVIDERS if p["id"] == pid), None)
