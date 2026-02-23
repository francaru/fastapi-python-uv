import re
from pathlib import Path
from typing import Dict, List

from fastapi_code_generator.parser import OpenAPIParser, Operation
from fastapi_code_generator.visitor import Visitor


def get_operations(parser: OpenAPIParser, model_path: Path) -> Dict[str, object]:
    operations = list(parser.operations.values())
    pattern = r"(\w+)\s*:"

    for op in operations:
        # Extract argument names from snake_case_arguments, and store in operation.
        argument_names = re.findall(pattern, op.snake_case_arguments)
        op.__dict__.update({"argument_names": argument_names})
        snake_case_arguments = [op.snake_case_arguments]

        # Add Response to the return type union.
        op.return_type = re.sub(r"Union\[(.*)\]", r"Union[Response, \1]", op.return_type)

        # Add dependency injection into router endpoints.
        snake_case_arguments.append("db: AsyncSession = Depends(get_db_session)")

        # Get the fist success status code from the list of responses.
        successful_status_code = int(
            next(code for code in op.responses.keys() if code.startswith("2"))
        )

        # Update operation dictionary with new values.
        op.__dict__.update(
            {
                "keyword_arguments": [f"{arg}={arg}" for arg in op.argument_names],
                "snake_case_arguments_modified": ", ".join(snake_case_arguments),
                "successful_status_code": successful_status_code,
            }
        )

    sorted_operations: List[Operation] = sorted(operations, key=lambda m: m.path)

    return {"operations": sorted_operations}


visit: Visitor = get_operations
