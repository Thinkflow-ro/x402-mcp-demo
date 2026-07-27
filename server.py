"""Real x402-protected FastAPI endpoint, running the installed x402==2.16.0
package against its default public facilitator (x402.org/facilitator) on Base
Sepolia testnet. Nothing here is hand-written protocol JSON -- every response
is produced by the library.
"""
import json
from pathlib import Path

from fastapi import FastAPI, Request
from x402.http import HTTPFacilitatorClient
from x402.http.middleware.fastapi import payment_middleware
from x402.http.types import PaymentOption, RouteConfig
from x402.mechanisms.evm.exact import register_exact_evm_server
from x402.server import x402ResourceServer

wallets = json.loads(Path(__file__).parent.joinpath("wallets.json").read_text())
MERCHANT_ADDRESS = wallets["merchant_address"]
NETWORK = "eip155:84532"  # Base Sepolia testnet

facilitator = HTTPFacilitatorClient()  # defaults to https://x402.org/facilitator
server = x402ResourceServer(facilitator)
register_exact_evm_server(server, networks=NETWORK)

routes = {
    "POST /mcp/tools/vendor_audit": RouteConfig(
        accepts=PaymentOption(
            scheme="exact",
            pay_to=MERCHANT_ADDRESS,
            price="$0.01",
            network=NETWORK,
        ),
        resource="https://api.example.com/mcp/tools/vendor_audit",
        description="Inspect an MCP server URL or repo; return monetization recommendations",
    ),
}

app = FastAPI()


@app.middleware("http")
async def x402_middleware(request: Request, call_next):
    return await payment_middleware(routes, server)(request, call_next)


@app.post("/mcp/tools/vendor_audit")
async def vendor_audit(request: Request):
    body = await request.json()
    return {
        "url": body.get("url", ""),
        "recommendation": "expose as a priced x402 tool at $0.01/call",
        "paid": True,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8402, log_level="info")
