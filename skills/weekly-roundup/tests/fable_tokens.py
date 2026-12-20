"""What a session's tokens cost, as Fable input tokens: counted here, apart from gather_data's own code, which is tested."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pricing import PRICING  # the price table only

FABLE_INPUT_PRICE = 10.0  # dollars a million tokens


def fable_tokens(model, count):
    """`count` is one model's tokens by kind, as gather_data pools them. An unknown model is priced as Sonnet 5."""
    price = PRICING.get(model) or PRICING["claude-sonnet-5"]
    cost = (
        count["input"] * price["in"]
        + count["output"] * price["out"]
        + count["cache_read"] * price["in"] * price.get("cache_read_mult", 0.1)
        + count["cache_5m"] * price["in"] * 1.25
        + count["cache_1h"] * price["in"] * 2.0
    )
    return cost / FABLE_INPUT_PRICE
