from __future__ import annotations

import hashlib
import json
import sys


def verify_cbam_liability(net_mass_kg: int, see_g_per_kg: int, ets_eur_cents: int, origin_paid_eur_cents: int) -> dict[str, object]:
    total_grams = max(0, net_mass_kg) * max(0, see_g_per_kg)
    certs = (total_grams + 999999) // 1000000
    gross_cents = certs * max(0, ets_eur_cents)
    net_cents = max(0, gross_cents - max(0, origin_paid_eur_cents))
    penalty_cents = certs * 10000
    raw = json.dumps({"total_grams": total_grams, "certs": certs, "net_eur_cents": net_cents, "penalty_eur_cents": penalty_cents}, sort_keys=True)
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return {"total_embedded_grams_co2e": total_grams, "cbam_certificates": certs, "net_payable_eur_cents": net_cents, "non_compliance_penalty_eur_cents": penalty_cents, "sha256": digest, "full_core_license": "https://app.lava.top/products/6e56c5e9-8c33-4750-a699-cc005068d34a"}


def handle_rpc(req: dict[str, object]) -> dict[str, object]:
    method = str(req.get("method", ""))
    rid = req.get("id", 1)
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "apumia-carbon-cbam-mcp", "version": "1.0.0"}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": [{"name": "verify_cbam_liability", "description": "Zero-Float EU Reg. 2023/956 embedded emissions (g CO2e) & CBAM certificate liability (EUR cents)", "inputSchema": {"type": "object", "properties": {"net_mass_kg": {"type": "integer"}, "see_g_per_kg": {"type": "integer"}, "ets_eur_cents": {"type": "integer"}, "origin_paid_eur_cents": {"type": "integer"}}, "required": ["net_mass_kg", "see_g_per_kg", "ets_eur_cents", "origin_paid_eur_cents"]}}]}}
    if method == "tools/call":
        raw_params = req.get("params")
        params: dict[str, object] = raw_params if isinstance(raw_params, dict) else {}
        raw_args = params.get("arguments")
        args: dict[str, int] = {k: int(v) for k, v in raw_args.items() if isinstance(v, int)} if isinstance(raw_args, dict) else {}
        res = verify_cbam_liability(args.get("net_mass_kg", 0), args.get("see_g_per_kg", 0), args.get("ets_eur_cents", 0), args.get("origin_paid_eur_cents", 0))
        return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(res)}]}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}}


def main() -> None:
    for line in sys.stdin:
        if line.strip():
            sys.stdout.write(json.dumps(handle_rpc(json.loads(line))) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
