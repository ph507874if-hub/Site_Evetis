
# PARTE SITE - modelos (CategoriaEvento, Evento, Inscricao, Certificado, Avaliacao)

from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey,
    DateTime, UniqueConstraint, Enum, func
)

from modelos_usuario import Base


class CategoriaEvento(Base):
    __tablename__ = "categorias_eventos"

    id_categoria = Column(Integer, primary_key=True, autoincrement=True)

    nome = Column(String(100), nullable=False, unique=True)

    descricao = Column(Text)

    data_criacao = Column(DateTime, server_default=func.now())


class Evento(Base):
    __tablename__ = "eventos"

    id = Column("id_evento", Integer, primary_key=True, autoincrement=True)

    titulo = Column(String(150), nullable=False)

    descricao = Column(Text)

    categoria_id = Column(
        "id_categoria",
        Integer,
        ForeignKey("categorias_eventos.id_categoria"),
        nullable=False
    )

    data_evento = Column(DateTime, nullable=False)

    localizacao = Column(String(200), nullable=False)

    status = Column(
        Enum("Concluido", "Pendente", "Cancelado"),
        nullable=False,
        default="Pendente"
    )

    data_criacao = Column(DateTime, server_default=func.now())


class Inscricao(Base):
    __tablename__ = "inscricoes"

    id = Column(Integer, primary_key=True, autoincrement=True)

    usuario_id = Column(
        Integer,
        ForeignKey("usuarios.id_usuario"),
        nullable=False
    )

    evento_id = Column(
        Integer,
        ForeignKey("eventos.id_evento"),
        nullable=False
    )

    status_do_usuario = Column(
        Enum("Presente", "Ausente"),
        nullable=False,
        default="Ausente"
    )

    data_hora = Column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("usuario_id", "evento_id"),
    )


class Certificado(Base):
    __tablename__ = "certificados"

    id_certificado = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    usuario_id = Column(
        Integer,
        ForeignKey("usuarios.id_usuario"),
        nullable=False
    )

    evento_id = Column(
        Integer,
        ForeignKey("eventos.id_evento"),
        nullable=False
    )

    codigo_validacao = Column(
        String(100),
        nullable=False,
        unique=True
    )

    data_emissao = Column(DateTime, server_default=func.now())

    arquivo = Column(String(255))


class Avaliacao(Base):
    __tablename__ = "avaliacoes"

    id = Column(Integer, primary_key=True, autoincrement=True)

    nota = Column(Integer, nullable=False)

    comentario = Column(String(500), nullable=False)

    usuario_id = Column(
        Integer,
        ForeignKey("usuarios.id_usuario"),
        nullable=False
    )

    evento_id = Column(
        Integer,
        ForeignKey("eventos.id_evento"),
        nullable=False
    )

    criada_em = Column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("usuario_id", "evento_id"),
    )
