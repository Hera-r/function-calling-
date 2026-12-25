from src.loader import FunctionDefinition


def build_prompt(question: str, functions: list[FunctionDefinition]) -> str:
    lines = []
    for fn in functions:
        params = ", ".join(
            f"{name}: {spec.type}" for name, spec in fn.parameters.items()
        )
        lines.append(f"- {fn.name}({params}): {fn.description}")
    functions_text = "\n".join(lines)

    return (
        "<|im_start|>system\n"
        "Choose the function that matches the user request.\n"
        "Reply only with JSON in this format: "
        '{"name": "<function name>", "parameters": {"<parameter>": <value>}}\n\n'
        f"Functions:\n{functions_text}<|im_end|>\n"
        f"<|im_start|>user\n{question}<|im_end|>\n"
        "<|im_start|>assistant\n"
        "<think>\n\n</think>\n\n"
    )
