# Modelos do sistema

## Diagrama de classes

```mermaid
classDiagram
    class CategoriaPessoa {
        +int id
        +str nome
        +str descricao
        +ativar()
    }
    class Pessoa {
        +int id
        +str nome
        +str documento
        +str contato
        +int categoria_id
        +atualizarDados()
    }
    class Veiculo {
        +int id
        +str placa
        +str modelo
        +str cor
        +int responsavel_id
        +vincularResponsavel()
    }
    class Porteiro {
        +int id
        +str nome
        +str login
        +str senha_hash
        +bool ativo
        +estaAtivo()
    }
    class Autorizacao {
        +int id
        +int veiculo_id
        +int pessoa_id
        +str destino
        +str motivo
        +datetime data_inicio
        +datetime data_fim
        +str status
        +estaValida()
        +revogar()
    }
    class Movimentacao {
        +int id
        +int autorizacao_id
        +int porteiro_id
        +str tipo
        +datetime data_hora
        +str observacao
    }

    CategoriaPessoa "1" --> "N" Pessoa
    Pessoa "1" --> "N" Veiculo
    Pessoa "1" --> "N" Autorizacao
    Veiculo "1" --> "N" Autorizacao
    Porteiro "1" --> "N" Movimentacao
    Autorizacao "1" --> "N" Movimentacao
```

## Modelo entidade-relacionamento

```mermaid
erDiagram
    CATEGORIA_PESSOA ||--o{ PESSOA : classifica
    PESSOA ||--o{ VEICULO : possui
    PESSOA ||--o{ AUTORIZACAO : recebe
    VEICULO ||--o{ AUTORIZACAO : vincula
    PORTEIRO ||--o{ MOVIMENTACAO : registra
    AUTORIZACAO ||--o{ MOVIMENTACAO : autoriza
```

## Modelo lógico-relacional

- `CategoriaPessoa(id, nome, descricao)`
- `Pessoa(id, nome, documento, contato, categoria_id)`
- `Veiculo(id, placa, modelo, cor, responsavel_id)`
- `Porteiro(id, nome, login, senha_hash, ativo)`
- `Autorizacao(id, veiculo_id, pessoa_id, destino, motivo, data_inicio, data_fim, status)`
- `Movimentacao(id, autorizacao_id, porteiro_id, tipo, data_hora, observacao)`

## Chaves estrangeiras

- `Pessoa.categoria_id -> CategoriaPessoa.id`
- `Veiculo.responsavel_id -> Pessoa.id`
- `Autorizacao.veiculo_id -> Veiculo.id`
- `Autorizacao.pessoa_id -> Pessoa.id`
- `Movimentacao.autorizacao_id -> Autorizacao.id`
- `Movimentacao.porteiro_id -> Porteiro.id`

Todas são relacionamentos 1:N. Os modelos implementados seguem exatamente estes nomes e campos no diretório `app/models`.
