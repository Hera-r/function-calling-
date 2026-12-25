from pydantic import BaseModel, ConfigDict

from src.loader import FunctionDefinition

TYPES = {"number": float, "integer": int, "string": str, "boolean": bool}

Value = bool | int | float | str


class FunctionCall(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)

    name: str
    parameters: dict[str, Value]


def find_function(name: str, functions: list[FunctionDefinition]) -> FunctionDefinition:
    for function in functions:
        if function.name == name:
            return function
    raise ValueError(f"Unknown function: {name}")


def validate_call(answer: str, functions: list[FunctionDefinition]) -> FunctionCall:
    """Return the call if it matches the chosen function, else raise an error."""
    call = FunctionCall.model_validate_json(answer)
    function = find_function(call.name, functions)

    if set(call.parameters) != set(function.parameters):
        raise ValueError(f"Wrong parameters for {call.name}: {list(call.parameters)}")

    for name, value in call.parameters.items():
        expected = function.parameters[name].type
        if expected == "number" and type(value) is int:
            call.parameters[name] = float(value)
        elif type(value) is not TYPES[expected]:
            raise TypeError(f"{name} should be a {expected}, got {value!r}")

    return call
