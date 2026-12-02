-- Executada por app.iniciar_banco, na mesma transação do esquema inicial.
-- Não cria eventos retroativos nem altera as reservas preexistentes.
ALTER TABLE bloqueios ADD COLUMN IF NOT EXISTS situacao varchar(10)
    NOT NULL DEFAULT 'ativo' CHECK (situacao IN ('ativo', 'encerrado'));

CREATE TABLE IF NOT EXISTS historico (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    entidade varchar(20) NOT NULL
        CHECK (entidade IN ('apartamento', 'usuario', 'reserva', 'bloqueio')),
    registro_id bigint NOT NULL,
    apartamento_id bigint,
    autor_id bigint NOT NULL REFERENCES usuarios(id),
    instante timestamptz NOT NULL DEFAULT clock_timestamp(),
    acao varchar(20) NOT NULL CHECK (acao IN ('CRIACAO', 'EDICAO', 'EXCLUSAO_LOGICA')),
    origem varchar(20) NOT NULL CHECK (origem IN ('api', 'bootstrap_local')),
    anterior jsonb,
    posterior jsonb NOT NULL
);
CREATE INDEX IF NOT EXISTS historico_por_item
    ON historico (entidade, registro_id, instante, id);
CREATE INDEX IF NOT EXISTS historico_por_apartamento
    ON historico (apartamento_id, instante, id) WHERE entidade = 'reserva';
CREATE INDEX IF NOT EXISTS historico_por_entidade_instante
    ON historico (entidade, instante, id);
