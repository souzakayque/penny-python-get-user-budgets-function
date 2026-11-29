from domain.dto.response_data import ResponseData
from business.get_user_budgets import run
from pennyutils.core.auth.validator import get_authenticated_user_id

def lambda_handler(event, context):
    try:
        # the user always comes from the token, never from the request data
        id_user = get_authenticated_user_id(event)
        if id_user is None:
            response = ResponseData(message="Unauthorized", status_code=401)
            return response.json

        result_handler = run(event, id_user)

        response = ResponseData(response=result_handler)
        return response.json

    except Exception as e:
        response = ResponseData(message=str(e), status_code=400)
        return response.json
