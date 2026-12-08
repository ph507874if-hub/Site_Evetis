// PARTE SITE - eventos, inscrições, avaliações (index) e criacao_de_eventos.html
let eventos = [];

// ---------- EVENTOS (index) ----------

function linkDetalhes(evento) {
    const parametros = new URLSearchParams({
        nome: evento.nome,
        tema: evento.categoria || "Outros",
        data: evento.data,
        local: evento.local,
        descricao: evento.descricao || "",
        organizador: evento.organizador || "Comunidade Encontraê"
    });

    return `evento.html?${parametros.toString()}`;
}

function renderizarEventos(listaEventos) {
    const lista = document.getElementById("lista-eventos");
    const mensagem = document.getElementById("sem-eventos");

    mensagem.classList.toggle("hidden", listaEventos.length > 0);
    lista.innerHTML = listaEventos.map(evento => `
        <article class="evento-card">
            <div class="evento-capa">
                <span>✦</span>
                <span class="categoria">${escapar(evento.categoria || "Outros")}</span>
            </div>
            <div class="evento-conteudo">
                <span class="evento-data">${escapar(formatarData(evento.data))}${evento.horario ? " · " + escapar(evento.horario) : ""}</span>
                <h3><a href="${escapar(linkDetalhes(evento))}">${escapar(evento.nome)}</a></h3>
                <p class="evento-descricao">${escapar(evento.descricao)}</p>
                <p class="evento-local">📍 ${escapar(evento.local)}</p>
                <div class="evento-rodape">
                    <span class="evento-organizador">${escapar(evento.organizador || "Encontraê")}</span>
                    <div>
                        <button class="btn btn-primary btn-inscrever"
                            type="button" data-acao="inscrever"
                            data-evento-id="${Number(evento.id)}">
                            Participar
                        </button>
                        <button class="btn btn-outline btn-inscrever"
                            type="button" data-acao="avaliar"
                            data-evento-id="${Number(evento.id)}">
                            Avaliar
                        </button>
                    </div>
                </div>
            </div>
        </article>
    `).join("");
}

function filtrarEventos() {
    const pesquisa = document.getElementById("pesquisa")
        .value.trim().toLocaleLowerCase("pt-BR");
    const categoria = document.getElementById("filtro-categoria").value;

    renderizarEventos(eventos.filter(evento => {
        const nome = String(evento.nome || "").toLocaleLowerCase("pt-BR");
        return nome.includes(pesquisa)
            && (categoria === "Todas" || evento.categoria === categoria);
    }));
}

async function carregarEventos() {
    try {
        eventos = await requisicao("/eventos");
        filtrarEventos();
        await carregarInscricoes();
    } catch (erro) {
        notificar(erro.message);
    }
}

// ---------- INSCRIÇÕES ----------

async function inscrever(eventoId) {
    if (!usuarioId()) {
        notificar("Entre na sua conta para se inscrever.");
        abrirConta(true);   // vem de js_usuario.js
        return;
    }

    try {
        const dados = await enviarJson("/inscricoes", "POST", {
            usuario_id: Number(usuarioId()),
            evento_id: eventoId
        });

        notificar(dados.mensagem);
        await carregarInscricoes();
    } catch (erro) {
        notificar(erro.message);
    }
}

async function carregarInscricoes() {
    const lista = document.getElementById("lista-inscricoes");
    const vazio = document.getElementById("sem-inscricoes");

    if (!lista || !vazio) {
        return;
    }

    if (!usuarioId()) {
        lista.innerHTML = "";
        vazio.textContent = "Entre na sua conta para visualizar suas inscrições.";
        vazio.style.display = "block";
        return;
    }

    try {
        const inscricoes = await requisicao("/inscricoes");
        const minhas = inscricoes.filter(
            i => Number(i.usuario_id) === Number(usuarioId())
        );

        vazio.textContent = "Você ainda não possui inscrições.";
        vazio.style.display = minhas.length ? "none" : "block";
        lista.innerHTML = minhas.map(inscricao => {
            const evento = eventos.find(
                item => Number(item.id) === Number(inscricao.evento_id)
            );

            return `
                <article class="inscricao-item">
                    <div>
                        <strong>${escapar(evento?.nome || "Evento")}</strong>
                        <small>Data da inscrição: ${escapar(formatarData(inscricao.data_inscricao))}</small>
                        <small>Presença: ${inscricao.presente ? "Confirmada" : "Pendente"}</small>
                    </div>
                </article>
            `;
        }).join("");
    } catch (erro) {
        notificar(erro.message);
    }
}

// ---------- AVALIAÇÕES ----------

function abrirAvaliacao(eventoId) {
    if (!usuarioId()) {
        notificar("Entre na sua conta para avaliar.");
        abrirConta(true);
        return;
    }

    document.getElementById("avaliacao-evento-id").value = eventoId;
    document.getElementById("modal-avaliacao").showModal();
}

// ---------- INICIAR O INDEX ----------

function iniciarIndex() {
    document.getElementById("pesquisa").addEventListener("input", filtrarEventos);
    document.getElementById("filtro-categoria").addEventListener("change", filtrarEventos);

    document.getElementById("lista-eventos").addEventListener("click", event => {
        const botao = event.target.closest("button[data-acao]");

        if (!botao) {
            return;
        }

        const eventoId = Number(botao.dataset.eventoId);
        if (botao.dataset.acao === "inscrever") {
            inscrever(eventoId);
        } else {
            abrirAvaliacao(eventoId);
        }
    });

    const modalAvaliacao = document.getElementById("modal-avaliacao");
    const formularioAvaliacao = document.getElementById("form-avaliacao");

    document.getElementById("fechar-avaliacao").onclick = () => modalAvaliacao.close();

    formularioAvaliacao.addEventListener("submit", async event => {
        event.preventDefault();

        try {
            const resposta = await enviarJson("/avaliacoes", "POST", {
                usuario_id: Number(usuarioId()),
                evento_id: Number(document.getElementById("avaliacao-evento-id").value),
                nota: Number(document.getElementById("nota-avaliacao").value),
                comentario: document.getElementById("comentario-avaliacao").value.trim()
            });

            formularioAvaliacao.reset();
            modalAvaliacao.close();
            notificar(resposta.mensagem);
        } catch (erro) {
            notificar(erro.message);
        }
    });

    carregarEventos();
}

// ---------- CRIAR EVENTO (criacao_de_eventos.html, só admin) ----------

function iniciarCriarEvento(formulario) {
    const botao = formulario.querySelector('button[type="submit"]');

    formulario.elements.data.min = new Date().toISOString().slice(0, 10);

    if (!usuarioId() || usuarioTipo() !== "admin") {
        botao.disabled = true;
        notificar(
            !usuarioId()
                ? "Entre com uma conta de administrador para criar eventos."
                : "Somente administradores podem criar eventos."
        );
        return;
    }

    formulario.addEventListener("submit", async event => {
        event.preventDefault();

        botao.disabled = true;

        // horario e organizador são opcionais: só vão se o campo existir no HTML
        const campo = nome => formulario.elements[nome]?.value.trim() || "";

        try {
            const resposta = await enviarJson("/eventos", "POST", {
                nome: campo("nome"),
                categoria: campo("categoria"),
                data: campo("data"),
                horario: campo("horario"),
                local: campo("local"),
                descricao: campo("descricao"),
                organizador: campo("organizador") || usuarioNome(),
                admin_id: Number(usuarioId())
            });

            notificar(resposta.mensagem);
            setTimeout(() => { window.location.href = "index.html#eventos"; }, 900);
        } catch (erro) {
            notificar(erro.message);
            botao.disabled = false;
        }
    });
}

if (document.getElementById("lista-eventos")) {
    iniciarIndex();
}

const formularioCriarEvento = document.getElementById("form-evento-pagina");
if (formularioCriarEvento) {
    iniciarCriarEvento(formularioCriarEvento);
}
