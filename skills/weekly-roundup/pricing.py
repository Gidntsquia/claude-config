"""What the tokens of each model cost, and the usage sums made from that."""

from dataclasses import dataclass

# Per-million-token USD list prices (source: platform.claude.com/docs/en/about-claude/pricing,
# checked 2026-11-16; the 5.6 models from Claude Code's changelog for 2.1.354, with the 5.5 models'
# cache-read rate). Cache reads default to 0.1x input; override with "cache_read_mult".
# Cache writes are 1.25x (5m) / 2x (1h) input. Update as pricing changes.
# "long_over": requests whose prompt (input + cache reads + cache writes) is over this many
# tokens are tallied under "<model>@long" and priced by that entry instead.
PRICING = {
    "claude-sonnet-5-6": {"in": 2.00, "out": 10.00, "cache_read_mult": 0.05, "display": "Sonnet 5.6"},
    "claude-sonnet-5-5": {"in": 2.00, "out": 10.00, "cache_read_mult": 0.05, "display": "Sonnet 5.5"},
    "claude-sonnet-5": {"in": 2.00, "out": 10.00, "display": "Sonnet 5"},
    "claude-opus-5-6": {"in": 4.00, "out": 20.00, "cache_read_mult": 0.05, "display": "Opus 5.6"},
    "claude-opus-5-5": {"in": 4.00, "out": 20.00, "cache_read_mult": 0.05, "display": "Opus 5.5"},
    "claude-opus-5": {"in": 5.00, "out": 25.00, "display": "Opus 5"},
    "claude-haiku-5-5": {"in": 0.10, "out": 0.50, "long_over": 100_000, "display": "Haiku 5.5"},
    "claude-haiku-5-5@long": {"in": 0.50, "out": 2.50, "display": "Haiku 5.5"},
    "claude-haiku-4-5-20251001": {"in": 1.00, "out": 5.00, "display": "Haiku 4.5"},
    "claude-fable-5-2": {"in": 8.00, "out": 40.00, "cache_read_mult": 0.025, "display": "Fable 5.2"},
    "claude-fable-5-1": {"in": 10.00, "out": 50.00, "cache_read_mult": 0.025, "display": "Fable 5.1"},
    "claude-fable-5": {"in": 10.00, "out": 50.00, "display": "Fable 5"},
    # Local models: free, so they add nothing to cost, FE tokens, or the weekly cap.
    "qwen3.5-9b-claude": {"in": 0.0, "out": 0.0, "display": "Qwen 3.5 9B (local)"},
    "qwen3.5-9b-claude-q4": {"in": 0.0, "out": 0.0, "display": "Qwen 3.5 9B Q4 (local)"},
}
FABLE_INPUT_RATE = 10.00  # $/M tokens, the FE-token normalization base

TOKEN_KEYS = ("input", "output", "cache_read", "cache_5m", "cache_1h")


def new_counts():
    return dict.fromkeys(TOKEN_KEYS, 0)


def base_model(model: str) -> str:
    """The model id without a pricing-tier suffix like "@long"."""
    return model.split("@", 1)[0]


def display_name(model: str) -> str:
    return PRICING[model]["display"] if model in PRICING else model


def price_row(model: str, input_t, output_t, cache_read_t, cache_5m_t, cache_1h_t):
    """(cost in USD, FE tokens). A model without a price counts as Sonnet 5; the output lists it as unpriced."""
    price = PRICING.get(model) or PRICING["claude-sonnet-5"]
    in_rate = price["in"]
    cost = (
        input_t * in_rate
        + output_t * price["out"]
        + cache_read_t * (in_rate * price.get("cache_read_mult", 0.1))
        + cache_5m_t * (in_rate * 1.25)
        + cache_1h_t * (in_rate * 2.0)
    ) / 1_000_000
    return cost, cost / (FABLE_INPUT_RATE / 1_000_000)


def price_tier(model: str, counts) -> str:
    """The PRICING entry one request is priced by: "<model>@long" when its prompt is over the model's "long_over"."""
    long_over = PRICING.get(model, {}).get("long_over")
    prompt = counts["input"] + counts["cache_read"] + counts["cache_5m"] + counts["cache_1h"]
    return f"{model}@long" if long_over and prompt > long_over else model


def is_free(model: str) -> bool:
    price = PRICING.get(model)
    return price is not None and price["in"] == 0 and price["out"] == 0


@dataclass
class Usage:
    fe: float = 0.0
    cost: float = 0.0
    raw: int = 0  # tokens as counted, of every kind

    def add(self, other):
        self.fe += other.fe
        self.cost += other.cost
        self.raw += other.raw


def priced(counts, model) -> Usage:
    cost, fe = price_row(model, *(counts[k] for k in TOKEN_KEYS))
    return Usage(fe, cost, sum(counts[k] for k in TOKEN_KEYS))


def total(usages) -> Usage:
    result = Usage()
    for usage in usages:
        result.add(usage)
    return result


def counts_by(sessions, key):
    """Sum the sessions' token counts into {key(model, effort): counts}."""
    sums = {}
    for session in sessions:
        for model, efforts in session["usage"].items():
            for effort, counts in efforts.items():
                slot = sums.setdefault(key(model, effort), new_counts())
                for k in TOKEN_KEYS:
                    slot[k] += counts[k]
    return sums


def counts_by_model(sessions):
    return counts_by(sessions, lambda model, effort: model)


def usage_by_model(sessions):
    """{model: Usage}; a pricing tier ("<model>@long") is a model of its own here."""
    return {model: priced(counts, model) for model, counts in counts_by_model(sessions).items()}


def percent(part, whole):
    return round(part / whole * 100, 2) if whole else 0
