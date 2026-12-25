from pathlib import Path
from typing import Literal

from pydantic import BaseModel, TypeAdapter


class Parameter(BaseModel):
    type: Literal["number", "integer", "string", "boolean"]


class FunctionDefinition(BaseModel):
    name: str
    description: str
    parameters: dict[str, Parameter]
    returns: Parameter


class Question(BaseModel):
    prompt: str


def load_functions(path: Path) -> list[FunctionDefinition]:
    adapter = TypeAdapter(list[FunctionDefinition])
    return adapter.validate_json(path.read_text(encoding="utf-8"))


def load_questions(path: Path) -> list[Question]:
    adapter = TypeAdapter(list[Question])
    return adapter.validate_json(path.read_text(encoding="utf-8"))
