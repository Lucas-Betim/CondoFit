# Casos de Teste — Histórico de Alterações

## 1. Objetivo

Validar o registro e a consulta do histórico de alterações
dos registros de negócio do CondoFit.

### **CT-HIS-01 — Registrar criação de um registro**

- **Objetivo:** verificar se a criação de um registro gera um evento de histórico.
- **Pré-condição:** usuário autenticado e autorizado a criar o registro.
- **Passos:**
  1. Criar um registro de negócio válido.
  2. Consultar o histórico de alterações.
  3. Localizar o evento correspondente.
- **Resultado esperado:** o evento registra a operação de criação, o usuário responsável, a data/hora e a identificação do registro criado.

### **CT-HIS-02 — Registrar edição de um registro**

- **Objetivo:** verificar se as alterações são rastreáveis.
- **Pré-condição:** existe um registro que pode ser editado.
- **Passos:**
  1. Editar um ou mais campos do registro.
  2. Consultar o histórico.
  3. Verificar os dados da alteração.
- **Resultado esperado:** o evento informa quais campos foram alterados, seus valores anteriores e posteriores, o autor e a data/hora da operação.

### **CT-HIS-03 — Registrar exclusão lógica**

- **Objetivo:** verificar se a exclusão de um registro é auditada.
- **Pré-condição:** existe um registro que pode ser excluído.
- **Passos:**
  1. Realizar a exclusão lógica do registro.
  2. Consultar o histórico de alterações.
- **Resultado esperado:** a operação de exclusão é registrada no histórico, identificando autor e data/hora, sem apagar fisicamente o registro de auditoria.

### **CT-HIS-04 — Identificar o responsável pela alteração**

- **Objetivo:** garantir a identificação correta do usuário que realizou uma operação.
- **Pré-condição:** dois usuários autenticados diferentes.
- **Passos:**
  1. O usuário A realiza uma operação.
  2. O usuário B realiza outra operação.
  3. Consultar os eventos gerados.
- **Resultado esperado:** cada evento é atribuído ao usuário que efetivamente realizou a operação, sem troca ou atribuição incorreta de autoria.

### **CT-HIS-05 — Registrar data e hora da alteração**

- **Objetivo:** verificar o registro temporal dos eventos.
- **Pré-condição:** sistema em funcionamento e usuário autenticado.
- **Passos:**
  1. Realizar uma operação de criação, edição ou exclusão.
  2. Consultar o evento gerado.
  3. Conferir a data e hora.
- **Resultado esperado:** o evento contém data e hora válidas, correspondentes ao momento da operação, considerando o padrão de horário adotado pelo sistema.

### **CT-HIS-06 — Consultar histórico de alterações**

- **Objetivo:** verificar se o histórico pode ser consultado e se as informações são apresentadas corretamente.
- **Pré-condição:** existem eventos de histórico previamente registrados.
- **Passos:**
  1. Acessar a consulta de histórico.
  2. Solicitar os eventos registrados.
  3. Conferir as informações retornadas.
- **Resultado esperado:** a consulta retorna os eventos disponíveis com operação, registro afetado, autor, data/hora e detalhes das alterações, quando aplicável.

### **CT-HIS-07 — Permitir consulta de histórico por todos os usuários**

- **Objetivo:** verificar se todos os usuários autorizados e autenticados podem consultar o histórico, conforme a premissa adotada.
- **Pré-condição:** existem eventos registrados e pelo menos dois usuários autenticados.
- **Passos:**
  1. Acessar a consulta com o usuário A.
  2. Acessar a consulta com o usuário B.
  3. Comparar o acesso e os dados retornados.
- **Resultado esperado:** ambos conseguem consultar o histórico, sem bloqueio indevido baseado no tipo de usuário.

### **CT-HIS-08 — Registrar edição de bloqueio de manutenção**

- **Objetivo:** verificar se alterações em bloqueios de manutenção geram eventos de histórico.
- **Pré-condição:** existe um bloqueio de manutenção que pode ser editado, conforme RF-09.
- **Passos:**
  1. Editar um bloqueio de manutenção.
  2. Consultar o histórico.
  3. Localizar o evento de edição.
- **Resultado esperado:** a alteração gera um evento que identifica o responsável, a data/hora e os valores anteriores e posteriores modificados no bloqueio.

## **5. Como isso entra na sua entrega**

Esses casos podem depois ser organizados em uma tabela de rastreabilidade:

|   |
| - |

Caso

|   |
| - |

Operação

|   |
| - |

Automatizável?

|   |
| - |

CT-HIS-01

|   |
| - |

Criação

|   |
| - |

Sim

|   |
| - |

CT-HIS-02

|   |
| - |

Edição

|   |
| - |

Sim

|   |
| - |

CT-HIS-03

|   |
| - |

Exclusão lógica

|   |
| - |

Sim

|   |
| - |

CT-HIS-04

|   |
| - |

Identificação do autor

|   |
| - |

Sim

|   |
| - |

CT-HIS-05

|   |
| - |

Data/hora

|   |
| - |

Sim

|   |
| - |

CT-HIS-06

|   |
| - |

Consulta

|   |
| - |

Sim

|   |
| - |

CT-HIS-07

|   |
| - |

Permissões de consulta

|   |
| - |

Sim

|   |
| - |

CT-HIS-08

|   |
| - |

Edição de manutenção

|   |
| - |

Sim

Essa parte n é pra por?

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
