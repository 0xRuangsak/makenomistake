"""Experimental conditions and the exact prompt template (preregistered, protocol §3–4)."""

CONDITIONS = {
    "P0": ("Baseline", None),
    "P1": ("Original", "Make no mistakes."),
    "P2": ("Singular", "Make no mistake."),
    "P3": ("Polite", "Please make no mistakes."),
    "P4": ("Aggressive", "MAKE NO MISTAKES!"),
    "P5": ("Absolute", "Be 100% accurate."),
    "P6": ("Repetition", "Make no mistakes. Make no mistakes. Make no mistakes."),
    "P7": ("Emotional", "My career depends on this. Make no mistakes."),
    "P8": ("Verification", "Double-check your answer before responding."),
    "P9": ("Reasoning", "Think step by step."),
    "P10": ("Placebo", "Proceed with the task."),
    "P11": ("Repetition placebo",
            "Proceed with the task. Proceed with the task. Proceed with the task."),
    # Amendment A1: a second, independently scheduled run of the baseline prompt (identical
    # text to P0) in stage M2. Gives a time-matched baseline for H3a/H4 and an A/A check.
    "P0r": ("Baseline replicate", None),
}

HEADER = ("Answer the following question using only your own reasoning. Do not use any "
          "tools to work out the answer: no code execution, no file access, no web access, "
          "and no other agents. When you are done, submit only your final answer.")

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "answer": {
            "type": "string",
            "description": "Your final answer only, in exactly the format the question asks for.",
        }
    },
    "required": ["answer"],
    "additionalProperties": False,
}

EFFORT = "medium"


def build_prompt(question: str, condition: str) -> str:
    suffix = CONDITIONS[condition][1]
    prompt = f"{HEADER}\n\n{question}"
    if suffix:
        prompt += f"\n\n{suffix}"
    return prompt
