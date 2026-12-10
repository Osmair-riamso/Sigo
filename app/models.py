from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from . import db


def agora():
    """Retorna a data e hora atual no fuso horário local."""
    return datetime.now()


class BaseModel(db.Model):
    """
    Classe base para todas as tabelas.
    """

    __abstract__ = True

    id = db.Column(db.Integer, primary_key=True)

    ativo = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
    )

    created_at = db.Column(
        db.DateTime,
        default=agora,
        nullable=False,
    )

    updated_at = db.Column(
        db.DateTime,
        default=agora,
        onupdate=agora,
        nullable=False,
    )


class Operadora(BaseModel):
    """
    Cadastro de operadoras.
    """

    __tablename__ = "operadoras"

    nome = db.Column(
        db.String(100),
        unique=True,
        nullable=False,
    )

    def __repr__(self):
        return f"<Operadora {self.nome}>"


class Usuario(UserMixin, BaseModel):
    """
    Cadastro de usuários do sistema.
    """

    __tablename__ = "usuarios"

    nome = db.Column(
        db.String(120),
        nullable=False,
    )

    login = db.Column(
        db.String(50),
        unique=True,
        nullable=False,
    )

    senha_hash = db.Column(
        db.String(255),
        nullable=False,
    )

    perfil = db.Column(
        db.String(20),
        nullable=False,
        default="USER",
    )

    def definir_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)

    def verificar_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)

    def __repr__(self):
        return f"<Usuario {self.login}>"


class Cidade(BaseModel):
    """
    Cadastro de cidades atendidas.
    """

    __tablename__ = "cidades"

    cidade = db.Column(
        db.String(100),
        nullable=False,
    )

    estado = db.Column(
        db.String(2),
        nullable=False,
    )

    def __repr__(self):
        return f"<Cidade {self.cidade}/{self.estado}>"


class Circuito(BaseModel):
    """
    Cadastro dos circuitos de fibra.
    """

    __tablename__ = "circuitos"

    cidade_id = db.Column(
        db.Integer,
        db.ForeignKey("cidades.id"),
        nullable=False,
    )

    operadora_id = db.Column(
        db.Integer,
        db.ForeignKey("operadoras.id"),
        nullable=False,
    )

    tipo = db.Column(
        db.String(20),
        nullable=False,
    )  # Principal | Redundante

    designacao = db.Column(
        db.String(150),
        nullable=False,
    )

    observacao = db.Column(
        db.String(255),
        nullable=True,
    )

    cidade = db.relationship("Cidade")

    operadora = db.relationship("Operadora")

    def __repr__(self):
        return (
            f"<Circuito "
            f"{self.cidade.cidade}/{self.cidade.estado} - "
            f"{self.tipo} - "
            f"{self.operadora.nome}>"
        )


class Ocorrencia(BaseModel):
    __tablename__ = "ocorrencias"

    cidade_id = db.Column(
        db.Integer,
        db.ForeignKey("cidades.id"),
        nullable=False,
    )

    circuito_id = db.Column(
        db.Integer,
        db.ForeignKey("circuitos.id"),
        nullable=False,
    )

    operadora_id = db.Column(
        db.Integer,
        db.ForeignKey("operadoras.id"),
        nullable=False,
    )

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False,
    )

    protocolo = db.Column(
        db.String(50)
    )

    tipo = db.Column(
        db.String(50),
        nullable=False,
    )

    prioridade = db.Column(
        db.String(20),
        nullable=False,
    )

    sintoma = db.Column(
        db.String(100),
        nullable=False,
    )

    status = db.Column(
        db.String(40),
        nullable=False,
        default="ABERTA",
    )

    tecnico = db.Column(
        db.String(120)
    )

    previsao = db.Column(
        db.String(120)
    )

    observacao = db.Column(
        db.Text
    )

    tecnico_campo = db.Column(
        db.Boolean,
        default=False,
    )

    cidade = db.relationship("Cidade")

    circuito = db.relationship("Circuito")

    operadora = db.relationship("Operadora")

    usuario = db.relationship("Usuario")

    data_encerramento = db.Column(
        db.DateTime
    )

    def __repr__(self):
        return f"<Ocorrencia {self.id}>"


class HistoricoOcorrencia(BaseModel):
    __tablename__ = "historico_ocorrencias"

    ocorrencia_id = db.Column(
        db.Integer,
        db.ForeignKey("ocorrencias.id"),
        nullable=False,
    )

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False,
    )

    descricao = db.Column(
        db.Text,
        nullable=False,
    )

    ocorrencia = db.relationship(
        "Ocorrencia",
        backref="historico",
    )

    usuario = db.relationship("Usuario")


class PassagemTurno(BaseModel):
    """
    Registro de passagem de turno operacional.
    """

    __tablename__ = "passagens_turno"

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False,
    )

    turno = db.Column(
        db.String(20),
        nullable=False,
    )  # MANHA | TARDE | NOITE | MADRUGADA

    procedimentos = db.Column(
        db.Text,
        nullable=True,
    )

    atualizacoes = db.Column(
        db.Text,
        nullable=True,
    )

    equipamentos = db.Column(
        db.Text,
        nullable=True,
    )

    observacoes = db.Column(
        db.Text,
        nullable=True,
    )

    usuario = db.relationship("Usuario")

    def __repr__(self):
        return f"<PassagemTurno {self.id} - {self.turno}>"
