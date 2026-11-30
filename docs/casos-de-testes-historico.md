# Casos de Teste — Histórico de Alterações

## 1. Objetivo

Validar o registro e a consulta do histórico de alterações
dos registros de negócio do CondoFit.

## 2. Casos de teste

### CT-HIS-01 — Registrar criação de um registro

| Campo | Descrição |
|---|---|
| Objetivo | Verificar se a criação gera evento de histórico. |
| Pré-condições | Usuário autenticado e autorizado a criar o registro. |
| Passos | 1. Criar um registro válido. 2. Consultar o histórico. 3. Localizar o evento. |
| Resultado esperado | O evento registra operação, responsável, data/hora e identificação do registro. |
| Tipo de teste | Integração |
| Automatizável | Sim |
| Status | Não executado |
