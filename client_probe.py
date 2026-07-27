"""Real agent-side x402 client: signs an actual payment payload against the
server's real 402 requirements, using a freshly generated Base Sepolia account
with zero balance. The facilitator's rejection of that payment is a genuine
protocol response, not a constructed example -- this is the article's
'what breaks' evidence.

Manual round trip (no ready-made httpx/requests transport ships in x402==2.16.0
-- PaymentRoundTripper is a callback helper meant to be wired into a custom
transport, not a drop-in one) mirroring exactly what that helper does inside.
"""
import json
from pathlib import Path

import httpx
from eth_account import Account
from x402.client import x402ClientSync
from x402.http import x402HTTPClientSync
from x402.mechanisms.evm.exact import register_exact_evm_client
from x402.mechanisms.evm.signers import EthAccountSigner

wallets = json.loads(Path(__file__).parent.joinpath("wallets.json").read_text())
agent_account = Account.from_key(wallets["agent_key"])
print(f"paying account (zero balance, Base Sepolia testnet): {agent_account.address}\n")

signer = EthAccountSigner(agent_account)
client = x402ClientSync()
register_exact_evm_client(client, signer, networks="eip155:84532")
http_client = x402HTTPClientSync(client)

URL = "http://127.0.0.1:8402/mcp/tools/vendor_audit"
BODY = {"url": "https://example.com/mcp"}

with httpx.Client(timeout=30.0) as session:
    r1 = session.post(URL, json=BODY)
    print(f"round 1 (no payment): {r1.status_code}")
    if r1.status_code != 402:
        print(r1.text)
        raise SystemExit(0)

    payment_required = http_client.get_payment_required_response(r1.headers.get, r1.content)
    payload = http_client.create_payment_payload(payment_required)
    payment_headers = http_client.encode_payment_signature_header(payload)
    print("signed a real payment payload with the zero-balance account")

    r2 = session.post(URL, json=BODY, headers=payment_headers)
    print(f"\nround 2 (signed payment attached): {r2.status_code}")
    for k, v in r2.headers.items():
        if "payment" in k.lower():
            print(f"  header {k}: {v}")
    print("body:", r2.text)
