import json
import os
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _stub(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    sys.modules[name] = module
    return module


# pennyutils abre conexão com o banco no import; os testes usam stubs.
for pkg in ['pennyutils', 'pennyutils.core', 'pennyutils.core.auth', 'pennyutils.core.dtos',
            'pennyutils.domain', 'pennyutils.domain.handlers']:
    _stub(pkg)
_stub('pennyutils.core.auth.validator', get_authenticated_user_id=MagicMock())
_stub('pennyutils.domain.handlers.budget_handler', get_user_budgets=MagicMock())

import app  # noqa: E402
from business import get_user_budgets  # noqa: E402

USER = 7
SAVED = {'id_budget': 3, 'de_budget': 'Mercado', 'no_budget_value': 500.0}
BODY = {'id_expense_subcategory': 17, 'no_budget_value': 500, 'de_budget': 'Mercado'}
TOKEN = 'Bearer secret-token'


def make_event(query=None):
    event = {'headers': {'authorization': TOKEN}}
    if query is not None:
        event['queryStringParameters'] = query
    return event


@patch.object(app, 'get_authenticated_user_id', return_value=USER)
class LambdaTest(unittest.TestCase):
    def call(self, event=None):
        result = app.lambda_handler(make_event() if event is None else event, None)
        self.assertEqual(result['headers']['Access-Control-Allow-Origin'], '*')
        return result['statusCode'], json.loads(result['body'])

    @patch.object(get_user_budgets, 'get_user_budgets')
    def test_unauthorized_returns_401(self, use_case, auth):
        auth.return_value = None

        status, body = self.call()

        self.assertEqual((status, body['message']), (401, 'Unauthorized'))
        use_case.assert_not_called()

    def test_authentication_failure_returns_400(self, auth):
        auth.side_effect = RuntimeError('auth lambda unreachable')
        self.assertEqual(self.call()[0], 400)

    @patch.object(get_user_budgets, 'get_user_budgets', side_effect=RuntimeError('db down'))
    def test_unexpected_error_returns_400(self, use_case, auth):
        status, body = self.call()
        self.assertEqual(status, 400)
        self.assertIn('db down', body['message'])

    @patch('builtins.print')
    @patch.object(get_user_budgets, 'get_user_budgets', return_value=SAVED)
    def test_the_token_is_not_logged(self, use_case, log, auth):
        self.call()
        self.assertNotIn('secret-token', str(log.call_args_list))

    @patch.object(get_user_budgets, 'get_user_budgets', return_value=SAVED)
    def test_lists_only_the_token_user_in_the_chosen_month(self, use_case, auth):
        event = {**make_event({'month': '10', 'year': '2026', 'id_user': '999'}),
                 'pathParameters': {'id_user': '999'}}

        status, body = self.call(event)

        self.assertEqual((status, body['response']), (200, SAVED))
        use_case.assert_called_once_with(USER, '10', '2026')

    @patch.object(get_user_budgets, 'get_user_budgets', return_value=SAVED)
    def test_without_query_string_uses_the_default_month(self, use_case, auth):
        for event in (make_event(), {**make_event(), 'queryStringParameters': None}):
            with self.subTest(event=event):
                self.call(event)
                use_case.assert_called_with(USER, None, None)

    @patch.object(get_user_budgets, 'get_user_budgets', side_effect=ValueError('O mês deve estar entre 1 e 12.'))
    def test_invalid_period_returns_400(self, use_case, auth):
        status, body = self.call(make_event({'month': '13', 'year': '2026'}))
        self.assertEqual((status, body['message']), (400, 'O mês deve estar entre 1 e 12.'))


if __name__ == '__main__':
    unittest.main()
