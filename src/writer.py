import json
from pathlib import Path

from pydantic import BaseModel

from src.validation import FunctionCall, Value


class Result(BaseModel):
    prompt: str
    name: str
    parameters: dict[str, Value]


class ResultWriter(BaseModel):
    """Collect the valid calls, then write them all to one JSON file."""

    path: Path
    results: list[Result] = []

    def add(self, prompt: str, call: FunctionCall) -> None:
        result = Result(prompt=prompt, name=call.name, parameters=call.parameters)
        self.results.append(result)

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = [result.model_dump() for result in self.results]
        text = json.dumps(data, indent=2, ensure_ascii=False)
        self.path.write_text(text + "\n", encoding="utf-8")
