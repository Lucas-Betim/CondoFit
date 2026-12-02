CREATE TABLE IF NOT EXISTS apartamentos (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    bloco varchar(30) NOT NULL CHECK (length(trim(bloco)) > 0),
    numero varchar(20) NOT NULL CHECK (length(trim(numero)) > 0),
    UNIQUE (bloco, numero)
);

CREATE TABLE IF NOT EXISTS usuarios (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome varchar(100) NOT NULL,
    email varchar(254) NOT NULL UNIQUE,
    senha_hash text NOT NULL,
    apartamento_id bigint REFERENCES apartamentos(id),
    administrador boolean NOT NULL DEFAULT false,
    CHECK (administrador OR apartamento_id IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS sessoes (
    token_hash text PRIMARY KEY,
    usuario_id bigint NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    expira_em timestamptz NOT NULL
);

CREATE TABLE IF NOT EXISTS reservas (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    morador_id bigint NOT NULL REFERENCES usuarios(id),
    apartamento_id bigint NOT NULL REFERENCES apartamentos(id),
    data date NOT NULL,
    hora_inicio time NOT NULL,
    hora_fim time NOT NULL,
    situacao varchar(10) NOT NULL DEFAULT 'ativa' CHECK (situacao IN ('ativa', 'cancelada')),
    criado_em timestamptz NOT NULL DEFAULT now(),
    CHECK (hora_fim > hora_inicio),
    CHECK (hora_fim = hora_inicio + interval '1 hour')
);

CREATE UNIQUE INDEX IF NOT EXISTS uma_reserva_ativa_por_dia
    ON reservas (apartamento_id, data) WHERE situacao = 'ativa';
CREATE INDEX IF NOT EXISTS reservas_por_data ON reservas (data);

CREATE TABLE IF NOT EXISTS bloqueios (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    data date NOT NULL,
    hora_inicio time NOT NULL,
    hora_fim time NOT NULL,
    motivo varchar(300) NOT NULL,
    situacao varchar(10) NOT NULL DEFAULT 'ativo' CHECK (situacao IN ('ativo', 'encerrado')),
    criado_por bigint NOT NULL REFERENCES usuarios(id),
    criado_em timestamptz NOT NULL DEFAULT now(),
    CHECK (hora_fim > hora_inicio)
);
CREATE INDEX IF NOT EXISTS bloqueios_por_data ON bloqueios (data);
