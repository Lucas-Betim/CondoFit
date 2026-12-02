import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from psycopg import Error

from app.erros import ErroNegocio
from app.rotas import router

app = FastAPI(title='CondoFit', version='0.2.0', description='Reservas da academia do condomínio')
app.include_router(router)


@app.exception_handler(ErroNegocio)
def erro_negocio(request: Request, erro: ErroNegocio):
    headers = {'WWW-Authenticate': 'Bearer'} if erro.status == 401 else None
    return JSONResponse(status_code=erro.status, content={'detail': erro.mensagem}, headers=headers)


@app.exception_handler(Error)
def erro_banco(request: Request, erro: Error):
    logging.getLogger(__name__).warning('Operação no banco não confirmada')
    return JSONResponse(status_code=503, content={'detail': 'Operação no banco não confirmada'})


@app.get('/saude', tags=['sistema'])
def saude():
    return {'status': 'ok'}
