import unittest
from datetime import datetime, timedelta

from sqlmodel import Session, SQLModel, create_engine, select

from app.models import Autorizacao


class AutorizacaoDatetimeTests(unittest.TestCase):
    def test_sqlite_local_datetime_can_be_checked_after_reload(self):
        engine = create_engine("sqlite://")
        SQLModel.metadata.create_all(engine)
        inicio = datetime(2026, 11, 27, 14, 0)
        agora = inicio + timedelta(minutes=30)

        with Session(engine) as session:
            session.add(
                Autorizacao(
                    veiculo_id=1,
                    pessoa_id=1,
                    destino="Portaria",
                    motivo="Visita",
                    data_inicio=inicio,
                    data_fim=inicio + timedelta(hours=1),
                )
            )
            session.commit()
            autorizacao = session.exec(select(Autorizacao)).one()

            self.assertIsNone(autorizacao.data_inicio.tzinfo)
            self.assertTrue(autorizacao.esta_valida(agora))


if __name__ == "__main__":
    unittest.main()
