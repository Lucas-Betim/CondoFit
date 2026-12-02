from datetime import date, datetime, time, timezone
from typing import Any, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    field_validator,
    model_validator,
)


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


class ReservaAdministrativaResposta(ReservaResposta):
    bloco: str
    numero: str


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
    situacao: Literal['ativo', 'encerrado']


class BloqueioEditar(Modelo):
    motivo: str | None = Field(default=None, min_length=3, max_length=300)
    hora_fim: time | None = None

    @field_validator('hora_fim')
    @classmethod
    def fim_local(cls, valor):
        if valor is not None and valor.tzinfo is not None:
            raise ValueError('Informe somente a hora local, sem fuso')
        return valor

    @model_validator(mode='after')
    def alteracao_informada(self):
        alteracoes_informadas = self.model_dump(exclude_unset=True)
        if not alteracoes_informadas:
            raise ValueError('Informe motivo ou hora_fim com um valor válido')

        for valor in alteracoes_informadas.values():
            if valor is None:
                raise ValueError('Informe motivo ou hora_fim com um valor válido')
        return self


class HistoricoFiltros(Modelo):
    entidade: Literal['apartamento', 'usuario', 'reserva', 'bloqueio'] | None = None
    registro_id: int | None = Field(default=None, gt=0)
    apartamento_id: int | None = Field(default=None, gt=0)
    acao: Literal['CRIACAO', 'EDICAO', 'EXCLUSAO_LOGICA'] | None = None
    inicio: datetime | None = None
    fim: datetime | None = None
    pagina: int = Field(default=1, ge=1)
    limite: int = Field(default=20, ge=1, le=100)

    @field_validator('inicio', 'fim')
    @classmethod
    def instante_com_fuso(cls, valor):
        if valor is not None:
            if valor.tzinfo is None or valor.utcoffset() is None:
                raise ValueError('Informe o instante com fuso, por exemplo 2026-12-02T10:00:00Z')
            return valor.astimezone(timezone.utc)
        return valor

    @model_validator(mode='after')
    def intervalo_valido(self):
        if self.inicio is None or self.fim is None:
            return self
        if self.inicio > self.fim:
            raise ValueError('O início não pode ser posterior ao fim')
        return self


class HistoricoResposta(Modelo):
    id: int
    entidade: Literal['apartamento', 'usuario', 'reserva', 'bloqueio']
    registro_id: int
    autor_id: int
    instante: datetime
    acao: Literal['CRIACAO', 'EDICAO', 'EXCLUSAO_LOGICA']
    origem: Literal['api', 'bootstrap_local']
    anterior: dict[str, Any] | None
    posterior: dict[str, Any]

    @field_validator('instante')
    @classmethod
    def instante_utc(cls, valor):
        return valor.astimezone(timezone.utc)


class HorarioResposta(Modelo):
    hora_inicio: time
    hora_fim: time
    disponivel: bool
    motivo: str | None = None
