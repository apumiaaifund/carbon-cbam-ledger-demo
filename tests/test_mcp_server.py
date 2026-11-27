from __future__ import annotations

from src.mcp_server import handle_rpc, verify_cbam_liability


def test_mcp_cbam() -> None:
    out = verify_cbam_liability(250000, 1850, 8500, 120000)
    assert out["cbam_certificates"] == 463
    assert out["net_payable_eur_cents"] == 3815500
    rpc = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert "result" in rpc
