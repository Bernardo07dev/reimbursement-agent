from openai import pydantic_function_tool
from pydantic import create_model
from collections.abc import Callable
from typing import Any
import inspect
from src.utils.tool_storage import tools_map
from opentelemetry import trace

tracer = trace.get_tracer(__name__)

@tracer.start_as_current_span("tool_call")
def tool(function: Callable):
    span = trace.get_current_span(function.__name__)
    span.set_attribute("tool_name", "prebuilt-receipt")

    sig = inspect.signature(function)
    fields: dict[str, tuple[Any, Any]] = {}

    for param in sig.parameters.values():
        annotation = param.annotation if param.annotation is not inspect.Parameter.empty else Any
        default = param.default if param.default is not inspect.Parameter.empty else ...
        fields[param.name] = (annotation, default)

    model_name = "".join(word.capitalize() for word in function.__name__.split("_"))
    model = create_model(model_name, **fields)

    schema = pydantic_function_tool(
        model,
        name=function.__name__,
        description=inspect.getdoc(function) or "",
    )

    tools_map[function.__name__] = {"schema": schema, "fn": function}
    return function


if __name__ == "__main__":
    from src.extractors.document import extract_doc
    print(tool(extract_doc))
    print(tools_map)
