"""Generate two throwaway EOAs for the demo: one to receive (merchant), one to
pay (agent). Both are freshly generated, hold zero funds on any network, and
exist ONLY to produce authentic protocol responses for the article -- never
reuse these keys for anything real."""
import json
from pathlib import Path

from eth_account import Account

merchant = Account.create()
agent = Account.create()

out = {
    "merchant_address": merchant.address,
    "merchant_key": merchant.key.hex(),
    "agent_address": agent.address,
    "agent_key": agent.key.hex(),
}
Path(__file__).parent.joinpath("wallets.json").write_text(json.dumps(out, indent=2))
print("merchant (payTo):", merchant.address)
print("agent    (payer):", agent.address, "-- zero balance, testnet only")
