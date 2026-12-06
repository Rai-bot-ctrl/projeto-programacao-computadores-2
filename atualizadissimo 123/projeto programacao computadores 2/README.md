# Sistema de Controle de Acesso da Portaria

Projeto de exemplo para fins acadêmicos, desenvolvido com FastAPI, SQLModel,
SQLite, Jinja2, HTML, CSS e JavaScript.

## Requisitos

- Windows
- Python 3.10 ou superior

## Instalação e execução

No Windows, dê dois cliques em `iniciar.bat` ou execute `.\iniciar.bat` no
terminal do VS Code, a partir da pasta raiz do projeto. O script usa o Python
disponível no computador, cria ou recria a `.venv` se ela estiver inválida,
instala as dependências quando necessário e inicia o servidor. Não é preciso
ativar o ambiente virtual manualmente.

É necessário ter Python 3.10 ou superior instalado. O script prefere o
launcher `py` do Windows e usa `python` como alternativa.

Acesse `http://127.0.0.1:8000/login`.

## Dados de demonstração

Ao criar o banco pela primeira vez, a aplicação cria dados claramente
demonstrativos:

- Login: `porteiro`
- Senha: `porteiro123`

Os dados podem ser excluídos ou substituídos em ambiente real.

## Estrutura

```text
.
├── app/                 # Aplicação FastAPI
├── docs/                # Documentação do projeto
├── .venv/               # Criado automaticamente na primeira execução
├── controle_acesso.db   # Banco SQLite local
├── iniciar.bat
├── .gitignore
├── requirements.txt
└── README.md
```
