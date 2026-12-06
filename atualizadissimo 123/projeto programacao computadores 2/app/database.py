from typing import Annotated

from fastapi import Depends
from sqlalchemy import event
from sqlmodel import SQLModel, Session, create_engine


DATABASE_URL = "sqlite:///controle_acesso.db"
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False, "timeout": 30},
)


@event.listens_for(engine, "connect")
def configurar_sqlite(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.close()


def criar_banco_tabelas():
    SQLModel.metadata.create_all(engine)


def get_sessao():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_sessao)]
