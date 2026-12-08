
# ARQUIVO PRINCIPAL - junta a parte USUÁRIO e a parte SITE

from flask import Flask, abort, send_from_directory
from flask_cors import CORS

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# =========================
# IMPORTAÇÃO DOS MODELOS
# =========================

from modelos_usuario import Base
import modelos_site  # Registra as tabelas do site no Base

# =========================
# IMPORTAÇÃO DAS ROTAS
# =========================

from rotas_usuario import registrar_rotas_usuario
from rotas_site import registrar_rotas_site

# =========================
# CONFIGURAÇÃO DO FLASK
# =========================

app = Flask(__name__)
CORS(app)

# =========================
# CONEXÃO COM MYSQL
# =========================

DATABASE_URL = "mysql+pymysql://root:SUA_SENHA@localhost:3306/site_de_eventos"

engine = create_engine(
    DATABASE_URL,
    echo=True
)

Session = sessionmaker(
    bind=engine,
    expire_on_commit=False
)

# =========================
# CRIAÇÃO DAS TABELAS
# =========================

Base.metadata.create_all(engine)

# =========================
# REGISTRO DAS ROTAS
# =========================

registrar_rotas_usuario(app, Session)
registrar_rotas_site(app, Session)

# =========================
# ARQUIVOS DO SITE
# =========================

EXTENSOES_PUBLICAS = (".html", ".css", ".js")


@app.route("/")
def inicio():
    return send_from_directory(app.root_path, "index.html")


@app.route("/<string:nome>")
def arquivos(nome):
    if not nome.lower().endswith(EXTENSOES_PUBLICAS):
        abort(404)

    return send_from_directory(app.root_path, nome)


# =========================
# EXECUÇÃO
# =========================

if __name__ == "__main__":
    app.run(debug=True)
