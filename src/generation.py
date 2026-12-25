from llm_sdk import Small_LLM_Model
from src.loader import FunctionDefinition

MAX_NEW_TOKENS = 200
NAME_PREFIX = '{"name": "'
PARAMETERS_PREFIX = ', "parameters": {'


def encode(model: Small_LLM_Model, text: str) -> list[int]:
    """Turn a text into a simple list of tokens."""
    tokens: list[int] = model.encode(text)[0].tolist()
    return tokens


def generate_name(
    model: Small_LLM_Model, ids: list[int], names: list[str]
) -> list[int]:
    """Pick one of the names; the returned tokens include the closing quote."""
    candidates = [encode(model, name + '"') for name in names]
    generated: list[int] = []

    while generated not in candidates:
        n = len(generated)
        allowed = {c[n] for c in candidates if c[:n] == generated}
        logits = model.get_logits_from_input_ids(ids + generated)
        generated.append(max(allowed, key=lambda i: logits[i]))

    return generated


def generate(
    model: Small_LLM_Model, prompt: str, functions: list[FunctionDefinition]
) -> str:
    """Write the whole answer of the model, as JSON text."""
    names = [function.name for function in functions]
    end_tokens = encode(model, "<|im_end|>") + encode(model, "<|endoftext|>")

    ids = encode(model, prompt)
    answer = encode(model, NAME_PREFIX)
    answer += generate_name(model, ids + answer, names)
    answer += encode(model, PARAMETERS_PREFIX)

    for _ in range(MAX_NEW_TOKENS):
        logits = model.get_logits_from_input_ids(ids + answer)
        best_token = logits.index(max(logits))
        if best_token in end_tokens:
            break
        answer.append(best_token)

    return model.decode(answer)
