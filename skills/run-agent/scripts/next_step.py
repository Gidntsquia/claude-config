"""The two lines an agent ends with: a sentence saying what to run next and when, then the /run-agent line."""

from agent_defaults import DEFAULT_PROMPT_AGENTS
from caller import claude_argv, flag_value
from words import in_quotes


def sentence(agent, prompt):
    caller = flag_value(claude_argv(), "--agent")
    if agent == "worker" and caller == "evaluator":
        return "Next, after reading this eval, rerun the worker here:"
    if agent == "worker":
        return "Next, once the plan looks right, start the worker here:"
    if agent == "evaluator":
        return f"Next, check this work with the evaluator {'on your phone' if prompt == 'phone' else 'here'}:"
    if agent == "planner" and "EVAL" in prompt:
        return "Next, after reading this eval, replan here:"
    return f"Next, start the {agent} agent here:"


def print_next(agent="worker", *prompt_words):
    """No model or effort is named: each agent starts on its own default, never on the calling session's."""
    default = "." if agent in DEFAULT_PROMPT_AGENTS else ""
    prompt = " ".join(prompt_words) if prompt_words else default
    print(sentence(agent, prompt))
    print(f"/run-agent {agent}" + (f" {in_quotes(prompt)}" if prompt else ""))
    return 0
