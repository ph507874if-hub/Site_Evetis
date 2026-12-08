# ARQUIVO PRINCIPAL - junta a parte USUÁRIO e a parte SITE
from flask import Flask, abort, send_from_directory
from flask_cors import CORS
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from modelos_usuario import Base
from rotas_usuario import registrar_rotas_usuario
import modelos_site  # registra as tabelas do site no Base
from rotas_site import registrar_rotas_site

app = Flask(__name__)
CORS(app)

# Para MySQL, troque pela linha abaixo (pip install pymysql):
# engine = create_engine("mysql+pymysql://USUARIO:SENHA@localhost/encontrae")
engine = create_engine("sqlite:///database.db")
Session = sessionmaker(bind=engine)
Base.metadata.create_all(engine)

registrar_rotas_usuario(app, Session)
registrar_rotas_site(app, Session)

# O Flask entrega qualquer .html, .css ou .js que esteja na mesma pasta do app.py
EXTENSOES_PUBLICAS = (".html", ".css", ".js")


@app.route("/")
def inicio():
    return send_from_directory(app.root_path, "index.html")


@app.route("/<string:nome>")
def arquivos(nome):
    if not nome.lower().endswith(EXTENSOES_PUBLICAS):
        abort(404)
    return send_from_directory(app.root_path, nome)


if __name__ == "__main__":
    app.run(debug=True)
