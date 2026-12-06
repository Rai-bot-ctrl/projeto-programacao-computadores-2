from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from hashlib import pbkdf2_hmac
from secrets import token_urlsafe
from urllib.parse import urlencode

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import select

from app.database import SessionDep, criar_banco_tabelas, engine
from app.models import (
    Autorizacao,
    CategoriaPessoa,
    Movimentacao,
    Pessoa,
    Porteiro,
    Veiculo,
)


SESSOES: dict[str, int] = {}


def criar_hash(senha: str) -> str:
    return pbkdf2_hmac("sha256", senha.encode(), b"projeto-acesso", 100_000).hex()


def conferir_hash(senha: str, hash_salvo: str) -> bool:
    return criar_hash(senha) == hash_salvo


def semear_banco():
    from sqlmodel import Session

    with Session(engine) as session:
        if not session.exec(select(Porteiro)).first():
            categorias = [
                ("Visitante", "Pessoa que comparece para uma visita."),
                ("Prestador de serviços", "Profissional que executa um serviço."),
                ("Fornecedor", "Representante de empresa fornecedora."),
                ("Responsável", "Responsável por pessoa vinculada à instituição."),
                ("Representante", "Representante institucional ou empresarial."),
            ]
            objetos = [CategoriaPessoa(nome=n, descricao=d) for n, d in categorias]
            session.add_all(objetos)
            session.add(
                Porteiro(
                    nome="Porteiro Demonstrativo",
                    login="porteiro",
                    senha_hash=criar_hash("porteiro123"),
                )
            )
            session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    criar_banco_tabelas()
    semear_banco()
    yield


app = FastAPI(title="Sistema de Controle de Acesso da Portaria", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


def obter_porteiro(request: Request, session: SessionDep):
    token = request.cookies.get("sessao")
    porteiro_id = SESSOES.get(token or "")
    if porteiro_id is None:
        return None
    return session.get(Porteiro, porteiro_id)


def exigir_login(request: Request, session: SessionDep):
    porteiro = obter_porteiro(request, session)
    if porteiro is None:
        return None
    return porteiro


@app.get("/login", response_class=HTMLResponse)
async def tela_login(request: Request, erro: str | None = None):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"erro": erro},
    )


@app.post("/login")
async def realizar_login(request: Request, session: SessionDep, login: str = Form(...), senha: str = Form(...)):
    porteiro = session.exec(select(Porteiro).where(Porteiro.login == login.strip())).first()
    if not porteiro or not porteiro.esta_ativo() or not conferir_hash(senha, porteiro.senha_hash):
        return RedirectResponse(url="/login?erro=Login ou senha inválidos", status_code=303)

    token = token_urlsafe(32)
    SESSOES[token] = porteiro.id
    resposta = RedirectResponse(url="/", status_code=303)
    resposta.set_cookie("sessao", token, httponly=True, samesite="lax")
    return resposta


@app.get("/logout")
async def logout(request: Request):
    token = request.cookies.get("sessao")
    if token:
        SESSOES.pop(token, None)
    resposta = RedirectResponse(url="/login", status_code=303)
    resposta.delete_cookie("sessao")
    return resposta


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, session: SessionDep):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)

    entradas = session.exec(select(Movimentacao).where(Movimentacao.tipo == "ENTRADA").order_by(Movimentacao.data_hora.desc())).all()
    saindo = session.exec(select(Movimentacao).where(Movimentacao.tipo == "SAIDA").order_by(Movimentacao.data_hora.desc())).all()
    recentes = session.exec(select(Movimentacao).order_by(Movimentacao.data_hora.desc()).limit(8)).all()
    autorizadas = session.exec(select(Autorizacao).where(Autorizacao.status == "ATIVA")).all()
    pessoas = session.exec(select(Pessoa)).all()
    veiculos = session.exec(select(Veiculo)).all()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "porteiro": porteiro,
            "pagina": "dashboard",
            "totais": {
                "pessoas": len(pessoas),
                "veiculos": len(veiculos),
                "autorizacoes": len(autorizadas),
                "entradas": len(entradas),
                "saidas": len(saindo),
            },
            "recentes": recentes,
        },
    )


@app.get("/pessoas", response_class=HTMLResponse)
async def listar_pessoas(request: Request, session: SessionDep, busca: str = ""):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)
    consulta = select(Pessoa)
    if busca:
        consulta = consulta.where(Pessoa.nome.icontains(busca) | Pessoa.documento.icontains(busca))
    pessoas = session.exec(consulta.order_by(Pessoa.nome)).all()
    categorias = session.exec(select(CategoriaPessoa).order_by(CategoriaPessoa.nome)).all()
    return templates.TemplateResponse(
        request=request,
        name="pessoas.html",
        context={"porteiro": porteiro, "pagina": "pessoas", "pessoas": pessoas, "categorias": categorias, "busca": busca},
    )


@app.post("/pessoas")
async def cadastrar_pessoa(
    request: Request,
    session: SessionDep,
    nome: str = Form(...),
    documento: str = Form(...),
    contato: str = Form(...),
    categoria_id: int = Form(...),
):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)
    pessoa = Pessoa(nome=nome.strip(), documento=documento.strip(), contato=contato.strip(), categoria_id=categoria_id)
    session.add(pessoa)
    session.commit()
    return RedirectResponse(url="/pessoas", status_code=303)


@app.post("/pessoas/{pessoa_id}/excluir")
async def excluir_pessoa(request: Request, pessoa_id: int, session: SessionDep):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)
    pessoa = session.get(Pessoa, pessoa_id)
    if pessoa:
        session.delete(pessoa)
        session.commit()
    return RedirectResponse(url="/pessoas", status_code=303)


@app.get("/veiculos", response_class=HTMLResponse)
async def listar_veiculos(request: Request, session: SessionDep, busca: str = ""):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)
    consulta = select(Veiculo)
    if busca:
        consulta = consulta.where(Veiculo.placa.icontains(busca) | Veiculo.modelo.icontains(busca))
    veiculos = session.exec(consulta.order_by(Veiculo.placa)).all()
    pessoas = session.exec(select(Pessoa).order_by(Pessoa.nome)).all()
    return templates.TemplateResponse(
        request=request,
        name="veiculos.html",
        context={"porteiro": porteiro, "pagina": "veiculos", "veiculos": veiculos, "pessoas": pessoas, "busca": busca},
    )


@app.post("/veiculos")
async def cadastrar_veiculo(
    request: Request,
    session: SessionDep,
    placa: str = Form(...),
    modelo: str = Form(...),
    cor: str = Form(...),
    responsavel_id: int = Form(...),
):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)
    veiculo = Veiculo(
        placa=placa.strip().upper(),
        modelo=modelo.strip(),
        cor=cor.strip(),
        responsavel_id=responsavel_id,
    )
    session.add(veiculo)
    session.commit()
    return RedirectResponse(url="/veiculos", status_code=303)


@app.post("/veiculos/{veiculo_id}/excluir")
async def excluir_veiculo(request: Request, veiculo_id: int, session: SessionDep):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)
    veiculo = session.get(Veiculo, veiculo_id)
    if veiculo:
        session.delete(veiculo)
        session.commit()
    return RedirectResponse(url="/veiculos", status_code=303)


@app.get("/autorizacoes", response_class=HTMLResponse)
async def listar_autorizacoes(request: Request, session: SessionDep, erro: str | None = None):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)
    autorizacoes = session.exec(select(Autorizacao).order_by(Autorizacao.id.desc())).all()
    veiculos = session.exec(select(Veiculo).order_by(Veiculo.placa)).all()
    pessoas = session.exec(select(Pessoa).order_by(Pessoa.nome)).all()
    return templates.TemplateResponse(
        request=request,
        name="autorizacoes.html",
        context={
            "porteiro": porteiro,
            "pagina": "autorizacoes",
            "autorizacoes": autorizacoes,
            "veiculos": veiculos,
            "pessoas": pessoas,
            "agora": datetime.now(),
            "fim_sugerido": datetime.now() + timedelta(hours=1),
            "erro": erro,
        },
    )


@app.post("/autorizacoes")
async def cadastrar_autorizacao(
    request: Request,
    session: SessionDep,
    veiculo_id: int = Form(...),
    pessoa_id: int = Form(...),
    destino: str = Form(...),
    motivo: str = Form(...),
    data_inicio: str = Form(...),
    data_fim: str = Form(...),
):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)
    if not session.get(Pessoa, pessoa_id) or not session.get(Veiculo, veiculo_id):
        return RedirectResponse(
            url=f"/autorizacoes?{urlencode({'erro': 'Selecione uma pessoa e um veículo cadastrados.'})}",
            status_code=303,
        )
    try:
        inicio = datetime.fromisoformat(data_inicio)
        fim = datetime.fromisoformat(data_fim)
    except ValueError:
        return RedirectResponse(
            url=f"/autorizacoes?{urlencode({'erro': 'Informe datas de início e fim válidas.'})}",
            status_code=303,
        )
    if fim < inicio:
        return RedirectResponse(
            url=f"/autorizacoes?{urlencode({'erro': 'O final não pode ser anterior ao início.'})}",
            status_code=303,
        )
    autorizacao = Autorizacao(
        veiculo_id=veiculo_id,
        pessoa_id=pessoa_id,
        destino=destino.strip(),
        motivo=motivo.strip(),
        data_inicio=inicio,
        data_fim=fim,
    )
    session.add(autorizacao)
    session.commit()
    return RedirectResponse(url="/autorizacoes", status_code=303)


@app.post("/autorizacoes/{autorizacao_id}/revogar")
async def revogar_autorizacao(request: Request, autorizacao_id: int, session: SessionDep):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)
    autorizacao = session.get(Autorizacao, autorizacao_id)
    if autorizacao:
        autorizacao.revogar()
        session.commit()
    return RedirectResponse(url="/autorizacoes", status_code=303)


@app.get("/movimentacoes", response_class=HTMLResponse)
async def listar_movimentacoes(
    request: Request,
    session: SessionDep,
    tipo: str = "",
    busca: str = "",
    erro: str | None = None,
):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)
    consulta = select(Movimentacao)
    if tipo:
        consulta = consulta.where(Movimentacao.tipo == tipo)
    movimentacoes = session.exec(consulta.order_by(Movimentacao.data_hora.desc())).all()
    agora = datetime.now()
    autorizacoes = session.exec(select(Autorizacao).where(Autorizacao.status == "ATIVA")).all()
    autorizacoes = [item for item in autorizacoes if item.esta_valida(agora)]
    return templates.TemplateResponse(
        request=request,
        name="movimentacoes.html",
        context={
            "porteiro": porteiro,
            "pagina": "movimentacoes",
            "movimentacoes": movimentacoes,
            "autorizacoes": autorizacoes,
            "tipo": tipo,
            "busca": busca,
            "erro": erro,
        },
    )


@app.post("/movimentacoes")
async def registrar_movimentacao(
    request: Request,
    session: SessionDep,
    autorizacao_id: int = Form(...),
    tipo: str = Form(...),
    observacao: str = Form(default=""),
):
    porteiro = exigir_login(request, session)
    if not porteiro:
        return RedirectResponse(url="/login", status_code=303)
    autorizacao = session.get(Autorizacao, autorizacao_id)
    if tipo not in {"ENTRADA", "SAIDA"}:
        return RedirectResponse(
            url=f"/movimentacoes?{urlencode({'erro': 'Selecione entrada ou saída.'})}",
            status_code=303,
        )
    if not autorizacao or not autorizacao.esta_valida():
        return RedirectResponse(
            url=f"/movimentacoes?{urlencode({'erro': 'A autorização não está válida neste momento. Verifique o período ou crie uma nova.'})}",
            status_code=303,
        )
    movimentacao = Movimentacao(
        autorizacao_id=autorizacao_id,
        porteiro_id=porteiro.id,
        tipo=tipo,
        observacao=observacao.strip() or None,
    )
    session.add(movimentacao)
    session.commit()
    return RedirectResponse(url="/movimentacoes", status_code=303)
