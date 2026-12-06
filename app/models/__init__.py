from datetime import datetime
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


def _horario_local_sem_fuso(valor: datetime) -> datetime:
    if valor.tzinfo is not None and valor.utcoffset() is not None:
        return valor.astimezone().replace(tzinfo=None)
    return valor


class CategoriaPessoa(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nome: str = Field(index=True, unique=True)
    descricao: str

    pessoas: list["Pessoa"] = Relationship(back_populates="categoria")

    def ativar(self) -> None:
        self.descricao = self.descricao.strip() if self.descricao else "Categoria de acesso"


class Pessoa(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nome: str = Field(index=True)
    documento: str = Field(index=True)
    contato: str
    categoria_id: int = Field(foreign_key="categoriapessoa.id")

    categoria: Optional["CategoriaPessoa"] = Relationship(back_populates="pessoas")
    veiculos: list["Veiculo"] = Relationship(back_populates="responsavel")
    autorizacoes: list["Autorizacao"] = Relationship(back_populates="pessoa")

    def atualizar_dados(self, nome: str, documento: str, contato: str) -> None:
        self.nome = nome.strip()
        self.documento = documento.strip()
        self.contato = contato.strip()


class Veiculo(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    placa: str = Field(index=True, unique=True)
    modelo: str
    cor: str
    responsavel_id: int = Field(foreign_key="pessoa.id")
    institucional: bool = Field(default=False, index=True)

    responsavel: Optional["Pessoa"] = Relationship(back_populates="veiculos")
    autorizacoes: list["Autorizacao"] = Relationship(back_populates="veiculo")

    def vincular_responsavel(self, pessoa_id: int) -> None:
        self.responsavel_id = pessoa_id


class Porteiro(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nome: str = Field(index=True)
    login: str = Field(index=True, unique=True)
    senha_hash: str
    ativo: bool = Field(default=True)

    movimentacoes: list["Movimentacao"] = Relationship(back_populates="porteiro")

    def esta_ativo(self) -> bool:
        return self.ativo


class Autorizacao(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    veiculo_id: int = Field(foreign_key="veiculo.id")
    pessoa_id: int = Field(foreign_key="pessoa.id")
    destino: str
    motivo: str
    data_inicio: datetime
    data_fim: datetime
    status: str = Field(default="ATIVA", index=True)

    veiculo: Optional["Veiculo"] = Relationship(back_populates="autorizacoes")
    pessoa: Optional["Pessoa"] = Relationship(back_populates="autorizacoes")
    movimentacoes: list["Movimentacao"] = Relationship(back_populates="autorizacao")

    def esta_valida(self, momento: datetime | None = None) -> bool:
        if self.status != "ATIVA":
            return False
        inicio = _horario_local_sem_fuso(self.data_inicio)
        fim = _horario_local_sem_fuso(self.data_fim)
        momento = _horario_local_sem_fuso(momento or datetime.now())
        return inicio <= momento <= fim

    def revogar(self) -> None:
        self.status = "REVOGADA"


class Movimentacao(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    autorizacao_id: int = Field(foreign_key="autorizacao.id")
    porteiro_id: int = Field(foreign_key="porteiro.id")
    tipo: str = Field(index=True)
    data_hora: datetime = Field(default_factory=datetime.now, index=True)
    observacao: str | None = None

    autorizacao: Optional["Autorizacao"] = Relationship(back_populates="movimentacoes")
    porteiro: Optional["Porteiro"] = Relationship(back_populates="movimentacoes")
