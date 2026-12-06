# Funcionalidades e arquitetura

## Funcionalidades

- Login seguro do porteiro com senha armazenada por hash.
- Dashboard com indicadores e movimentações recentes.
- CRUD básico de perfis de entrada.
- CRUD básico de veículos.
- Criação e revogação de autorizações.
- Registro de entrada e saída.
- Filtros por tipo de movimentação.
- Pesquisa de perfis e veículos.

## Fluxo principal

1. O porteiro faz login.
2. Cadastra ou consulta uma pessoa.
3. Cadastra um veículo vinculado à pessoa.
4. Cria uma autorização para o veículo.
5. Usa a autorização para registrar uma entrada ou saída.
6. Consulta o histórico no dashboard ou na tela de movimentações.

## Arquitetura

- `app/main.py`: inicialização, autenticação e rotas web.
- `app/database.py`: conexão SQLite e criação das tabelas.
- `app/models`: seis classes relacionais SQLModel/SQLAlchemy.
- `app/templates`: páginas Jinja2.
- `app/static/css`: identidade visual responsiva.
- `app/static/js`: pequenas melhorias de interface.
- `docs`: modelagem e documentação técnica.
