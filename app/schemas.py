from datetime import date, datetime, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr, field_validator


class Modelo(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)


class ApartamentoCriar(Modelo):
    bloco: str = Field(min_length=1, max_length=30)
    numero: str = Field(min_length=1, max_length=20)


class ApartamentoResposta(ApartamentoCriar):
    id: int


class MoradorCriar(Modelo):
    nome: str = Field(min_length=2, max_length=100)
    email: EmailStr
    senha: SecretStr = Field(min_length=8, max_length=128)
    apartamento_id: int = Field(gt=0)

    @field_validator('email')
    @classmethod
    def email_minusculo(cls, valor):
        return str(valor).lower()


class UsuarioResposta(Modelo):
    id: int
    nome: str
    email: str
    apartamento_id: int | None
    administrador: bool


class Login(Modelo):
    email: EmailStr
    senha: SecretStr = Field(min_length=1, max_length=128)

    @field_validator('email')
    @classmethod
    def email_minusculo(cls, valor):
        return str(valor).lower()


class TokenResposta(Modelo):
    access_token: str
    token_type: str = 'bearer'
    expira_em: datetime


class ReservaCriar(Modelo):
    data: date
    hora_inicio: time

    @field_validator('hora_inicio')
    @classmethod
    def hora_local(cls, valor):
        if valor.tzinfo is not None:
            raise ValueError('Informe somente a hora local do condomínio, sem fuso')
        return valor


class ReservaResposta(Modelo):
    id: int
    morador_id: int
    apartamento_id: int
    data: date
    hora_inicio: time
    hora_fim: time
    situacao: Literal['ativa', 'cancelada']
    criado_em: datetime
    notificacao: Literal['enviado', 'registrado_em_arquivo', 'falha'] | None = None


class Cancelamento(Modelo):
    confirmar: Literal[True]


class BloqueioCriar(ReservaCriar):
    hora_fim: time
    motivo: str = Field(min_length=3, max_length=300)

    @field_validator('hora_fim')
    @classmethod
    def fim_local(cls, valor):
        if valor.tzinfo is not None:
            raise ValueError('Informe somente a hora local, sem fuso')
        return valor


class BloqueioResposta(BloqueioCriar):
    id: int
    criado_por: int
    criado_em: datetime


class HorarioResposta(Modelo):
    hora_inicio: time
    hora_fim: time
    disponivel: bool
    motivo: str | None = None
