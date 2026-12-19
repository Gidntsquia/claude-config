"""The two lines an agent ends with: a sentence saying what to run next and when, then the /run-agent line."""

from agent_defaults import DEFAULT_PROMPT_AGENTS
from caller import claude_argv, flag_value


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


def print_next(agent="worker", prompt=None, *_):
    """No model or effort is named: each agent starts on its own default, never on the calling session's."""
    if prompt is None:
        prompt = "." if agent in DEFAULT_PROMPT_AGENTS else ""
    print(sentence(agent, prompt))
    # a `"` inside would end the quoted prompt, and the rest would be read as folders and times
    print(f"/run-agent {agent}" + (' "{}"'.format(prompt.replace('"', "'")) if prompt else ""))
    return 0
