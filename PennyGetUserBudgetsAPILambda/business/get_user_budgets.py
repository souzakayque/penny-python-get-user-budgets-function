from datetime import datetime
from typing import Any, Dict

from pennyutils.domain.handlers.budget_handler import get_user_budgets

def run(aws_payload: Dict[str, Any], id_user: int) -> Dict[str, Any]:
    print(f'{datetime.now()} Starting AWS lambda function')
    print(f'{datetime.now()} id_user: {id_user}')
    try:
        # without month and year the handler uses the current month
        parameters = aws_payload.get("queryStringParameters") or {}
        response = get_user_budgets(id_user, parameters.get('month'), parameters.get('year'))

        print(f'Request OK: id_user={id_user}')
        return response

    except ValueError as e:
        # keeps the message readable for the frontend
        print(f'Request Failed: Response {e}')
        raise
    except Exception as e:
        print(f'Request Failed: Response {e}')
        raise ValueError(f"Ocorreu um erro inesperado: {e}")
