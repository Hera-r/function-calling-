from llm_sdk import Small_LLM_Model

MAX_NEW_TOKENS = 200  # safety limit


def build_prompt(question: str) -> str:
    return (
        f"<|im_start|>user\n{question}<|im_end|>\n"
        "<|im_start|>assistant\n<think>\n\n</think>\n\n"
    )


def main() -> None:
    model = Small_LLM_Model()
    prompt = "What is the sum of 2 and 3 ?"  # hardcoded test prompt
    ids = model.encode(build_prompt(prompt))[0].tolist()
    best_tok = []
    end_tokens = {
        model.encode("<|im_end|>")[0].tolist()[0],
        model.encode("<|endoftext|>")[0].tolist()[0],
    }
    for _ in range(MAX_NEW_TOKENS):
        logits = model.get_logits_from_input_ids(ids)
        best_token = logits.index(max(logits))
        if best_token in end_tokens:
            break
        ids.append(best_token)
        best_tok.append(best_token)

    print(model.decode(best_tok))


if __name__ == "__main__":
    main()
