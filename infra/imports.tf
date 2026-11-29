# Adota no state os recursos criados por deploys antigos, feitos sem backend remoto.
# Pode ser removido depois do primeiro apply concluído com sucesso.
# O vínculo role/policy não precisa de import: anexar de novo não gera erro na AWS.

import {
  to = module.lambda_iam.aws_iam_role.penny_get_user_budgets_function_role
  id = "penny-get-user-budgets-function-role"
}

import {
  to = module.lambda_iam.aws_iam_policy.penny_get_user_budgets_function_policy
  id = "arn:aws:iam::730335418265:policy/penny-get-user-budgets-function-policy"
}

import {
  to = aws_lambda_function.penny_python_get_user_budgets_function
  id = "penny-python-get-user-budgets-function"
}
