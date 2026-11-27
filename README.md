# Sistema de Controle de Acesso da Portaria

Projeto para cadastro de acesso a portaria, desenvolvido com FastAPI, SQLModel,
SQLite, Jinja2, HTML, CSS e JavaScript.

## Requisitos

- Windows
- Python 3.10 ou superior

## Instalação e execução

```powershell
cd "C:\Users\almei\OneDrive\Documentos\projeto programacao computadores\sistema_controle_acesso"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Acesse `http://127.0.0.1:8000/login`.

## Dados de demonstração

Ao criar o banco pela primeira vez, a aplicação cria dados claramente
demonstrativos:

- Login: `porteiro`
- Senha: `porteiro123`

Os dados podem ser excluídos ou substituídos em ambiente real.

## Estrutura

```text
sistema_controle_acesso/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models/
│   ├── routers/
│   ├── templates/
│   └── static/
├── docs/
├── requirements.txt
└── README.md
```
