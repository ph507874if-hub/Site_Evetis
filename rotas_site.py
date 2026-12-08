# PARTE SITE - rotas (eventos, inscrições, certificados)
from datetime import date, datetime
from uuid import uuid4
from flask import request, jsonify

from modelos_usuario import Usuario
from modelos_site import Evento, Inscricao, Certificacao, Avaliacao


def evento_json(e):
    return {
        "id": e.id,
        "nome": e.nome,
        "categoria": e.categoria,
        "descricao": e.descricao,
        "data": e.data.isoformat(),
        "local": e.local,
        "horario": e.horario,
        "organizador": e.organizador,
        "admin_id": e.admin_id
    }


def inscricao_json(i):
    return {
        "id": i.id,
        "usuario_id": i.usuario_id,
        "evento_id": i.evento_id,
        "data_inscricao": i.data_inscricao.isoformat(),
        "presente": i.presente
    }


def registrar_rotas_site(app, Session):

    # ========== EVENTOS ==========

    @app.route("/eventos", methods=["GET"])
    def get_eventos():
        s = Session()
        try:
            eventos = s.query(Evento).order_by(Evento.data).all()
            return jsonify([evento_json(e) for e in eventos])
        finally:
            s.close()

    @app.route("/eventos/<int:id>", methods=["GET"])
    def get_evento_unico(id):
        s = Session()
        try:
            evento = s.get(Evento, id)
            if not evento:
                return jsonify({"mensagem": "Evento não encontrado!"}), 404
            return jsonify(evento_json(evento))
        finally:
            s.close()

    @app.route("/eventos", methods=["POST"])
    def add_evento():
        s = Session()
        try:
            dados = request.get_json(silent=True)

            if not dados:
                return jsonify({"mensagem": "Envie os dados do evento!"}), 400

            campos = ["nome", "categoria", "data", "local", "admin_id"]
            if any(c not in dados or dados[c] in (None, "") for c in campos):
                return jsonify({
                    "mensagem": "Informe nome, categoria, data, local e admin_id."
                }), 400

            administrador = s.get(Usuario, dados["admin_id"])
            if not administrador:
                return jsonify({"mensagem": "Administrador não encontrado!"}), 404
            if administrador.tipo != "admin":
                return jsonify({
                    "mensagem": "Somente administradores podem criar eventos."
                }), 403

            nome = dados["nome"].strip()
            categoria = dados["categoria"].strip()
            local = dados["local"].strip()
            descricao = dados.get("descricao", "").strip()

            if (
                not nome or len(nome) > 80
                or not categoria or len(categoria) > 50
                or not local or len(local) > 100
                or not descricao or len(descricao) > 500
            ):
                return jsonify({
                    "mensagem": "Revise os campos do evento e seus limites."
                }), 400

            try:
                data_evento = date.fromisoformat(dados["data"])
            except (ValueError, TypeError):
                return jsonify({
                    "mensagem": "Data inválida! Use o formato AAAA-MM-DD."
                }), 400

            horario = str(dados.get("horario") or "").strip()
            organizador = str(dados.get("organizador") or "").strip()

            if horario:
                try:
                    datetime.strptime(horario, "%H:%M")
                except ValueError:
                    return jsonify({"mensagem": "Horário inválido! Use HH:MM."}), 400

            if len(organizador) > 80:
                return jsonify({"mensagem": "Nome do organizador muito grande."}), 400

            evento = Evento(
                nome=nome, categoria=categoria, descricao=descricao,
                data=data_evento, local=local,
                horario=horario or None, organizador=organizador or None,
                admin_id=administrador.id
            )
            s.add(evento)
            s.commit()

            return jsonify({
                "mensagem": "Evento cadastrado com sucesso!",
                "id": evento.id
            }), 201

        except Exception as erro:
            s.rollback()
            print("Erro ao cadastrar evento:", erro)
            return jsonify({"mensagem": "Erro ao cadastrar evento."}), 500
        finally:
            s.close()

    @app.route("/eventos/<int:id>", methods=["PUT"])
    def atualizar_evento(id):
        s = Session()
        try:
            evento = s.get(Evento, id)
            if not evento:
                return jsonify({"mensagem": "Evento não encontrado!"}), 404

            dados = request.get_json(silent=True)
            if not dados:
                return jsonify({"mensagem": "Envie os dados do evento!"}), 400

            for campo in ("nome", "descricao", "local", "categoria"):
                if campo in dados:
                    setattr(evento, campo, dados[campo])

            if "data" in dados:
                try:
                    evento.data = date.fromisoformat(dados["data"])
                except (ValueError, TypeError):
                    s.rollback()
                    return jsonify({
                        "mensagem": "Data inválida! Use AAAA-MM-DD."
                    }), 400

            if "admin_id" in dados:
                administrador = s.get(Usuario, dados["admin_id"])
                if not administrador or administrador.tipo != "admin":
                    s.rollback()
                    return jsonify({
                        "mensagem": "Administrador não encontrado!"
                    }), 404
                evento.admin_id = administrador.id

            s.commit()
            return jsonify({"mensagem": "Evento atualizado com sucesso!"})

        except Exception as erro:
            s.rollback()
            print("Erro ao atualizar evento:", erro)
            return jsonify({"mensagem": "Erro ao atualizar evento."}), 500
        finally:
            s.close()

    @app.route("/eventos/<int:id>", methods=["DELETE"])
    def deletar_evento(id):
        s = Session()
        try:
            evento = s.get(Evento, id)
            if not evento:
                return jsonify({"mensagem": "Evento não encontrado!"}), 404

            if s.query(Inscricao).filter_by(evento_id=id).first():
                return jsonify({
                    "mensagem": "Não é possível excluir um evento que possui inscrições."
                }), 409

            s.delete(evento)
            s.commit()
            return jsonify({"mensagem": "Evento deletado com sucesso!"})

        except Exception as erro:
            s.rollback()
            print("Erro ao deletar evento:", erro)
            return jsonify({"mensagem": "Erro ao deletar evento."}), 500
        finally:
            s.close()

    # ========== INSCRIÇÕES ==========

    @app.route("/inscricoes", methods=["GET"])
    def get_inscricoes():
        s = Session()
        try:
            return jsonify([inscricao_json(i) for i in s.query(Inscricao).all()])
        finally:
            s.close()

    @app.route("/inscricoes/<int:id>", methods=["GET"])
    def get_inscricao_unica(id):
        s = Session()
        try:
            inscricao = s.get(Inscricao, id)
            if not inscricao:
                return jsonify({"mensagem": "Inscrição não encontrada!"}), 404
            return jsonify(inscricao_json(inscricao))
        finally:
            s.close()

    @app.route("/inscricoes", methods=["POST"])
    def add_inscricao():
        s = Session()
        try:
            dados = request.get_json(silent=True)

            if not dados or "usuario_id" not in dados or "evento_id" not in dados:
                return jsonify({"mensagem": "Informe usuario_id e evento_id."}), 400

            usuario = s.get(Usuario, dados["usuario_id"])
            if not usuario:
                return jsonify({"mensagem": "Usuário não encontrado!"}), 404

            evento = s.get(Evento, dados["evento_id"])
            if not evento:
                return jsonify({"mensagem": "Evento não encontrado!"}), 404

            if evento.data < date.today():
                return jsonify({
                    "mensagem": "Não é possível se inscrever em um evento encerrado."
                }), 400

            if s.query(Inscricao).filter_by(
                usuario_id=usuario.id, evento_id=evento.id
            ).first():
                return jsonify({
                    "mensagem": "Este usuário já está inscrito neste evento!"
                }), 409

            inscricao = Inscricao(
                usuario_id=usuario.id, evento_id=evento.id,
                data_inscricao=date.today(), presente=False
            )
            s.add(inscricao)
            s.commit()

            return jsonify({
                "mensagem": "Inscrição realizada com sucesso!",
                "id": inscricao.id
            }), 201

        except Exception as erro:
            s.rollback()
            print("Erro ao realizar inscrição:", erro)
            return jsonify({"mensagem": "Erro ao realizar inscrição."}), 500
        finally:
            s.close()

    @app.route("/inscricoes/<int:id>/presenca", methods=["PUT"])
    def confirmar_presenca(id):
        s = Session()
        try:
            inscricao = s.get(Inscricao, id)
            if not inscricao:
                return jsonify({"mensagem": "Inscrição não encontrada!"}), 404

            dados = request.get_json(silent=True) or {}
            if dados.get("presente") is not True:
                return jsonify({
                    "mensagem": "Envie presente: true para confirmar a presença."
                }), 400

            inscricao.presente = True
            s.commit()

            return jsonify({
                "mensagem": "Presença confirmada com sucesso!",
                "inscricao_id": inscricao.id,
                "presente": inscricao.presente
            })

        except Exception as erro:
            s.rollback()
            print("Erro ao confirmar presença:", erro)
            return jsonify({"mensagem": "Erro ao confirmar presença."}), 500
        finally:
            s.close()

    # ========== CERTIFICADOS ==========

    @app.route("/certificacoes", methods=["GET"])
    def get_certificacoes():
        s = Session()
        try:
            return jsonify([
                {
                    "id": c.id,
                    "codigo": c.codigo,
                    "data_emissao": c.data_emissao.isoformat(),
                    "inscricao_id": c.inscricao_id
                }
                for c in s.query(Certificacao).all()
            ])
        finally:
            s.close()

    @app.route("/certificacoes/<string:codigo>", methods=["GET"])
    def get_certificado_unico(codigo):
        s = Session()
        try:
            certificado = s.query(Certificacao).filter_by(
                codigo=codigo.upper()
            ).first()
            if not certificado:
                return jsonify({"mensagem": "Certificado não encontrado!"}), 404

            inscricao = s.get(Inscricao, certificado.inscricao_id)
            if not inscricao:
                return jsonify({
                    "mensagem": "Inscrição do certificado não encontrada!"
                }), 404

            evento = s.get(Evento, inscricao.evento_id)
            usuario = s.get(Usuario, inscricao.usuario_id)
            if not evento or not usuario:
                return jsonify({
                    "mensagem": "Dados do certificado incompletos!"
                }), 404

            return jsonify({
                "id": certificado.id,
                "codigo": certificado.codigo,
                "data_emissao": certificado.data_emissao.isoformat(),
                "usuario": usuario.nome,
                "evento": evento.nome,
                "data_evento": evento.data.isoformat(),
                "inscricao_id": inscricao.id
            })
        finally:
            s.close()

    @app.route("/certificacoes/emitir", methods=["POST"])
    def emitir_certificados():
        s = Session()
        try:
            emitidos = []

            for inscricao in s.query(Inscricao).all():
                evento = s.get(Evento, inscricao.evento_id)

                if (
                    not evento
                    or evento.data >= date.today()
                    or not inscricao.presente
                ):
                    continue

                if s.query(Certificacao).filter_by(
                    inscricao_id=inscricao.id
                ).first():
                    continue

                certificado = Certificacao(
                    codigo=uuid4().hex[:12].upper(),
                    data_emissao=date.today(),
                    inscricao_id=inscricao.id
                )
                s.add(certificado)
                s.flush()

                emitidos.append({
                    "id": certificado.id,
                    "codigo": certificado.codigo,
                    "inscricao_id": inscricao.id,
                    "usuario_id": inscricao.usuario_id,
                    "evento_id": inscricao.evento_id
                })

            s.commit()

            return jsonify({
                "mensagem": "Processamento de certificados concluído!",
                "quantidade_emitida": len(emitidos),
                "certificados": emitidos
            })

        except Exception as erro:
            s.rollback()
            print("Erro ao emitir certificados:", erro)
            return jsonify({"mensagem": "Erro ao emitir certificados."}), 500
        finally:
            s.close()

    @app.route("/usuarios/<int:id>/certificacoes", methods=["GET"])
    def get_certificados_usuario(id):
        s = Session()
        try:
            if not s.get(Usuario, id):
                return jsonify({"mensagem": "Usuário não encontrado!"}), 404

            resultado = []
            for inscricao in s.query(Inscricao).filter_by(usuario_id=id).all():
                certificado = s.query(Certificacao).filter_by(
                    inscricao_id=inscricao.id
                ).first()
                if certificado:
                    evento = s.get(Evento, inscricao.evento_id)
                    resultado.append({
                        "codigo": certificado.codigo,
                        "data_emissao": certificado.data_emissao.isoformat(),
                        "evento": evento.nome if evento else "Evento não encontrado"
                    })

            return jsonify(resultado)
        finally:
            s.close()

    # ========== AVALIAÇÕES ==========

    @app.route("/avaliacoes", methods=["POST"])
    def cadastrar_avaliacao():
        dados = request.get_json(silent=True) or {}

        usuario_id = dados.get("usuario_id")
        evento_id = dados.get("evento_id")
        nota = dados.get("nota")
        comentario = str(dados.get("comentario", "")).strip()

        if not usuario_id or not evento_id or nota is None or not comentario:
            return jsonify({"mensagem": "Preencha todos os campos!"}), 400

        try:
            nota = int(nota)
        except (ValueError, TypeError):
            return jsonify({"mensagem": "Nota inválida!"}), 400

        if nota < 1 or nota > 5:
            return jsonify({"mensagem": "A nota deve ser de 1 a 5!"}), 400
        if len(comentario) > 500:
            return jsonify({"mensagem": "Comentário muito grande!"}), 400

        s = Session()
        try:
            if not s.get(Usuario, usuario_id):
                return jsonify({"mensagem": "Usuário não encontrado!"}), 404
            if not s.get(Evento, evento_id):
                return jsonify({"mensagem": "Evento não encontrado!"}), 404

            if s.query(Avaliacao).filter_by(
                usuario_id=usuario_id, evento_id=evento_id
            ).first():
                return jsonify({"mensagem": "Você já avaliou este evento!"}), 409

            avaliacao = Avaliacao(
                usuario_id=usuario_id, evento_id=evento_id,
                nota=nota, comentario=comentario
            )
            s.add(avaliacao)
            s.commit()

            return jsonify({
                "mensagem": "Avaliação enviada com sucesso!",
                "id": avaliacao.id
            }), 201

        except Exception:
            s.rollback()
            app.logger.exception("Erro ao cadastrar avaliação")
            return jsonify({"mensagem": "Erro ao cadastrar avaliação."}), 500
        finally:
            s.close()
