from pathlib import Path

from llm_sdk import Small_LLM_Model
from src.generation import generate
from src.loader import load_functions, load_questions
from src.prompt import build_prompt
from src.validation import validate_call
from src.writer import ResultWriter

DATA_DIR = Path(__file__).parent / "data"
FUNCTIONS_PATH = DATA_DIR / "input" / "functions_definition.json"
QUESTIONS_PATH = DATA_DIR / "input" / "function_calling_tests.json"
RESULTS_PATH = DATA_DIR / "output" / "function_calling_results.json"


def main() -> None:
    model = Small_LLM_Model()
    functions = load_functions(FUNCTIONS_PATH)
    questions = load_questions(QUESTIONS_PATH)
    writer = ResultWriter(path=RESULTS_PATH)

    for question in questions:
        prompt = build_prompt(question.prompt, functions)
        answer = generate(model, prompt, functions)
        try:
            call = validate_call(answer, functions)
        except (TypeError, ValueError) as error:
            print(f"Invalid answer: {answer}\n{error}")
        else:
            print(call.model_dump_json())
            writer.add(question.prompt, call)

    writer.save()


if __name__ == "__main__":
    main()
