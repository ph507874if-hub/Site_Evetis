# PARTE SITE - modelos (Evento, Inscricao, Certificacao, Avaliacao)
from sqlalchemy import (
    Column, Integer, String, ForeignKey, Date, DateTime,
    Boolean, UniqueConstraint, func
)

from modelos_usuario import Base


class Evento(Base):
    __tablename__ = "eventos"

    id = Column(Integer, primary_key=True)
    nome = Column(String(80), nullable=False)
    categoria = Column(String(50), nullable=False, default="Outros")
    descricao = Column(String(500), nullable=False)
    data = Column(Date, nullable=False)
    local = Column(String(100), nullable=False)
    horario = Column(String(5))          # "19:30" (opcional)
    organizador = Column(String(80))     # nome exibido (opcional)
    admin_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)


class Inscricao(Base):
    __tablename__ = "inscricoes"
    __table_args__ = (UniqueConstraint("usuario_id", "evento_id"),)

    id = Column(Integer, primary_key=True)
    data_inscricao = Column(Date, nullable=False)
    presente = Column(Boolean, nullable=False, default=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    evento_id = Column(Integer, ForeignKey("eventos.id"), nullable=False)


class Certificacao(Base):
    __tablename__ = "certificacoes"

    id = Column(Integer, primary_key=True)
    codigo = Column(String(50), unique=True, nullable=False)
    data_emissao = Column(Date, nullable=False)
    inscricao_id = Column(
        Integer, ForeignKey("inscricoes.id"), unique=True, nullable=False
    )


class Avaliacao(Base):
    __tablename__ = "avaliacoes"
    __table_args__ = (UniqueConstraint("usuario_id", "evento_id"),)

    id = Column(Integer, primary_key=True)
    nota = Column(Integer, nullable=False)
    comentario = Column(String(500), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    evento_id = Column(Integer, ForeignKey("eventos.id"), nullable=False)
    criada_em = Column(DateTime, server_default=func.now())
