from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app import schemas, servicos

router = APIRouter()
autorizacao = HTTPBearer(auto_error=False)


def usuario_atual(credencial: HTTPAuthorizationCredentials | None = Depends(autorizacao)):
    if credencial is None:
        raise HTTPException(401, 'Informe um token de acesso', headers={'WWW-Authenticate': 'Bearer'})
    return servicos.autenticar_token(credencial.credentials)


@router.post('/login', tags=['acesso'], response_model=schemas.TokenResposta)
def entrar(entrada: schemas.Login):
    return servicos.entrar(str(entrada.email), entrada.senha.get_secret_value())


@router.get('/me', tags=['acesso'], response_model=schemas.UsuarioResposta)
def meu_usuario(usuario=Depends(usuario_atual)):
    return usuario


@router.post('/logout', tags=['acesso'], status_code=204)
def sair(usuario=Depends(usuario_atual), credencial=Depends(autorizacao)):
    servicos.sair(credencial.credentials)
    return Response(status_code=204)


@router.post('/apartamentos', tags=['cadastros'], status_code=201,
             response_model=schemas.ApartamentoResposta)
def criar_apartamento(entrada: schemas.ApartamentoCriar, usuario=Depends(usuario_atual)):
    return servicos.criar_apartamento(usuario, entrada.bloco, entrada.numero)


@router.get('/apartamentos', tags=['cadastros'], response_model=list[schemas.ApartamentoResposta])
def listar_apartamentos(usuario=Depends(usuario_atual)):
    return servicos.listar_apartamentos(usuario)


@router.post('/moradores', tags=['cadastros'], status_code=201,
             response_model=schemas.UsuarioResposta)
def cadastrar_morador(entrada: schemas.MoradorCriar, usuario=Depends(usuario_atual)):
    return servicos.cadastrar_morador(usuario, entrada)


@router.post('/reservas', tags=['reservas'], status_code=201,
             response_model=schemas.ReservaResposta, response_model_exclude_none=True)
def criar_reserva(entrada: schemas.ReservaCriar, usuario=Depends(usuario_atual)):
    return servicos.criar_reserva(usuario, entrada.data, entrada.hora_inicio)


@router.get('/reservas/minhas', tags=['reservas'], response_model=list[schemas.ReservaResposta],
            response_model_exclude_none=True)
def minhas_reservas(usuario=Depends(usuario_atual)):
    return servicos.minhas_reservas(usuario)


@router.get('/reservas', tags=['administração'],
            response_model=list[schemas.ReservaAdministrativaResposta],
            response_model_exclude_none=True)
def reservas_por_data(data: date = Query(...), usuario=Depends(usuario_atual)):
    return servicos.reservas_por_data(usuario, data)


@router.get('/reservas/{reserva_id}', tags=['reservas'], response_model=schemas.ReservaResposta,
            response_model_exclude_none=True)
def obter_reserva(reserva_id: int, usuario=Depends(usuario_atual)):
    return servicos.obter_reserva(usuario, reserva_id)


@router.post('/reservas/{reserva_id}/cancelar', tags=['reservas'],
             response_model=schemas.ReservaResposta, response_model_exclude_none=True)
def cancelar_reserva(reserva_id: int, entrada: schemas.Cancelamento, usuario=Depends(usuario_atual)):
    return servicos.cancelar_reserva(usuario, reserva_id)


@router.get('/horarios', tags=['reservas'], response_model=list[schemas.HorarioResposta])
def consultar_horarios(data: date = Query(...), usuario=Depends(usuario_atual)):
    return servicos.consultar_horarios(usuario, data)


@router.post('/bloqueios', tags=['administração'], status_code=201,
             response_model=schemas.BloqueioResposta)
def criar_bloqueio(entrada: schemas.BloqueioCriar, usuario=Depends(usuario_atual)):
    return servicos.criar_bloqueio(usuario, entrada)


@router.get('/bloqueios', tags=['reservas'], response_model=list[schemas.BloqueioResposta])
def listar_bloqueios(data: date = Query(...), usuario=Depends(usuario_atual)):
    return servicos.listar_bloqueios(usuario, data)


@router.patch('/bloqueios/{bloqueio_id}', tags=['administração'],
              response_model=schemas.BloqueioResposta)
def editar_bloqueio(bloqueio_id: int, entrada: schemas.BloqueioEditar, usuario=Depends(usuario_atual)):
    return servicos.alterar_bloqueio(usuario, bloqueio_id, entrada)


@router.post('/bloqueios/{bloqueio_id}/encerrar', tags=['administração'],
             response_model=schemas.BloqueioResposta)
def encerrar_bloqueio(bloqueio_id: int, entrada: schemas.Cancelamento, usuario=Depends(usuario_atual)):
    return servicos.alterar_bloqueio(usuario, bloqueio_id, encerrar=True)


@router.get('/historico', tags=['histórico'], response_model=list[schemas.HistoricoResposta])
def consultar_historico(filtros: Annotated[schemas.HistoricoFiltros, Query()],
                       usuario=Depends(usuario_atual)):
    return servicos.consultar_historico(usuario, filtros)
