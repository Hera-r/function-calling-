import json
from pathlib import Path

import pytest

from src.loader import FunctionDefinition, load_functions
from src.prompt import build_prompt
from src.validation import FunctionCall, validate_call
from src.writer import ResultWriter

ADD = {
    "name": "fn_add_numbers",
    "description": "Add two numbers.",
    "parameters": {"a": {"type": "number"}, "b": {"type": "number"}},
    "returns": {"type": "number"},
}
FUNCTIONS = [FunctionDefinition.model_validate(ADD)]


def test_load_functions(tmp_path: Path) -> None:
    path = tmp_path / "functions.json"
    path.write_text(json.dumps([ADD]))

    functions = load_functions(path)

    assert functions[0].name == "fn_add_numbers"
    assert list(functions[0].parameters) == ["a", "b"]


def test_load_functions_without_name(tmp_path: Path) -> None:
    path = tmp_path / "functions.json"
    path.write_text('[{"description": "No name"}]')

    with pytest.raises(ValueError):
        load_functions(path)


def test_prompt_contains_question_and_function() -> None:
    prompt = build_prompt("What is 2 plus 3?", FUNCTIONS)

    assert "What is 2 plus 3?" in prompt
    assert "fn_add_numbers(a: number, b: number)" in prompt


def test_valid_answer() -> None:
    answer = '{"name": "fn_add_numbers", "parameters": {"a": 2, "b": 3}}'

    call = validate_call(answer, FUNCTIONS)

    assert call.name == "fn_add_numbers"
    assert call.parameters == {"a": 2, "b": 3}


def test_missing_parameter() -> None:
    answer = '{"name": "fn_add_numbers", "parameters": {"a": 2}}'

    with pytest.raises(ValueError):
        validate_call(answer, FUNCTIONS)


def test_wrong_type() -> None:
    answer = '{"name": "fn_add_numbers", "parameters": {"a": "two", "b": 3}}'

    with pytest.raises(TypeError):
        validate_call(answer, FUNCTIONS)


def test_unknown_function() -> None:
    answer = '{"name": "fn_unknown", "parameters": {}}'

    with pytest.raises(ValueError):
        validate_call(answer, FUNCTIONS)


def test_save_results(tmp_path: Path) -> None:
    path = tmp_path / "output" / "results.json"
    call = FunctionCall(name="fn_greet", parameters={"name": "john"})

    writer = ResultWriter(path=path)
    writer.add("Greet john", call)
    writer.save()

    assert json.loads(path.read_text()) == [
        {"prompt": "Greet john", "name": "fn_greet", "parameters": {"name": "john"}}
    ]
