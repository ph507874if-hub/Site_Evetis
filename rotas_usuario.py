
rotas_usuario.py100%
# PARTE USUÁRIO - rotas (cadastro, login, sugestões)
from flask import request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

from modelo import Usuario, Sugestao


def registrar_rotas_usuario(app, Session):

    @app.route("/usuarios", methods=["POST"])
    def cadastrar_usuario():
        dados = request.get_json(silent=True) or {}

        nome = dados.get("nome", "").strip()
        email = dados.get("email", "").strip().lower()
        senha = dados.get("senha", "")

        if not nome or not email or not senha:
            return jsonify({"mensagem": "Preencha todos os campos!"}), 400
        if len(nome) > 80:
            return jsonify({"mensagem": "O nome deve ter no máximo 80 caracteres."}), 400
        if len(email) > 254 or "@" not in email:
            return jsonify({"mensagem": "E-mail inválido!"}), 400
        if len(senha) < 6:
            return jsonify({"mensagem": "A senha deve possuir pelo menos 6 caracteres."}), 400

        s = Session()
        try:
            if s.query(Usuario).filter_by(email=email).first():
                return jsonify({"mensagem": "Este e-mail já está cadastrado!"}), 409

            novo = Usuario(
                nome=nome,
                email=email,
                senha_hash=generate_password_hash(senha),
                tipo="usuario"  # admin nunca é criado por aqui
            )
            s.add(novo)
            s.commit()

            return jsonify({
                "mensagem": "Conta criada com sucesso! Agora é só entrar.",
                "id": novo.id
            }), 201

        except Exception:
            s.rollback()
            app.logger.exception("Erro ao cadastrar usuário")
            return jsonify({"mensagem": "Não foi possível realizar o cadastro."}), 500
        finally:
            s.close()

    @app.route("/login", methods=["POST"])
    def login():
        dados = request.get_json(silent=True) or {}

        email = dados.get("email", "").strip().lower()
        senha = dados.get("senha", "")

        if not email or not senha:
            return jsonify({"mensagem": "Informe e-mail e senha!"}), 400

        s = Session()
        try:
            usuario = s.query(Usuario).filter_by(email=email).first()

            if not usuario or not check_password_hash(usuario.senha_hash, senha):
                return jsonify({"mensagem": "E-mail ou senha incorretos!"}), 401

            return jsonify({
                "mensagem": "Login realizado com sucesso!",
                "id": usuario.id,
                "nome": usuario.nome,
                "tipo": usuario.tipo
            })
        finally:
            s.close()

    @app.route("/sugestoes", methods=["POST"])
    def cadastrar_sugestao():
        dados = request.get_json(silent=True) or {}

        tipo = dados.get("tipo", "").strip()
        categoria = (dados.get("categoria") or "Geral").strip() or "Geral"
        mensagem = dados.get("mensagem", "").strip()
        usuario_id = dados.get("usuario_id")

        if tipo not in ["Reclamação", "Sugestão", "Problema técnico", "Outro"]:
            return jsonify({"mensagem": "Tipo de mensagem inválido!"}), 400
        if not mensagem:
            return jsonify({"mensagem": "Escreva uma mensagem!"}), 400
        if len(mensagem) > 1000:
            return jsonify({"mensagem": "Mensagem muito grande!"}), 400
        if len(categoria) > 100:
            return jsonify({"mensagem": "Categoria muito grande!"}), 400

        s = Session()
        try:
            if usuario_id is not None and not s.get(Usuario, usuario_id):
                return jsonify({"mensagem": "Usuário não encontrado!"}), 404

            nova = Sugestao(
                tipo=tipo, categoria=categoria,
                mensagem=mensagem, usuario_id=usuario_id
            )
            s.add(nova)
            s.commit()

            return jsonify({
                "mensagem": "Mensagem enviada com sucesso!",
                "id": nova.id
            }), 201

        except Exception:
            s.rollback()
            app.logger.exception("Erro ao enviar sugestão")
            return jsonify({"mensagem": "Erro ao enviar mensagem."}), 500
        finally:
            s.close()

    @app.route("/usuarios/<int:id>/sugestoes", methods=["GET"])
    def listar_sugestoes_usuario(id):
        s = Session()
        try:
            if not s.get(Usuario, id):
                return jsonify({"mensagem": "Usuário não encontrado!"}), 404

            sugestoes = s.query(Sugestao).filter_by(usuario_id=id).order_by(
                Sugestao.criada_em.desc()
            ).all()

            return jsonify([
                {
                    "id": i.id,
                    "tipo": i.tipo,
                    "categoria": i.categoria,
                    "mensagem": i.mensagem,
                    "criada_em": i.criada_em.isoformat() if i.criada_em else None
                }
                for i in sugestoes
            ])
        finally:
            s.close()
Exibindo modelos_usuario.py…