from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()



# PARTE USUÁRIO - modelos (Usuario, Sugestao)
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True)
    nome = Column(String(80), nullable=False)
    email = Column(String(254), nullable=False, unique=True, index=True)
    senha_hash = Column(String(255), nullable=False)
    tipo = Column(String(20), nullable=False, default="usuario")  # "usuario" ou "admin"


class Sugestao(Base):
    __tablename__ = "sugestoes"

    id = Column(Integer, primary_key=True)
    tipo = Column(String(30), nullable=False)
    categoria = Column(String(100), nullable=False)
    mensagem = Column(String(1000), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    criada_em = Column(DateTime, server_default=func.now())


class Admin(Usuario):
    __mapper_args__ = {
        "polymorphic_identity": "admin"
    }


usuario = Usuario(
    nome="João",
    email="joao@email.com",
    idade=25,

)

admin = Admin(
    nome="Maria",
    email="maria@email.com",
    idade=30,

)