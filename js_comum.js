// COMUM - carregar PRIMEIRO em todas as páginas
// Se o front-end ficar hospedado em outro lugar (ex.: GitHub Pages),
// coloque aqui o endereço público do seu servidor Flask.
const BACKEND_PUBLICO = "";

const API_URL = BACKEND_PUBLICO
    || (window.location.protocol === "file:"
        ? "http://127.0.0.1:5000"
        : window.location.origin);

const usuarioId = () => localStorage.getItem("usuarioId");
const usuarioNome = () => localStorage.getItem("usuarioNome");
const usuarioTipo = () => localStorage.getItem("usuarioTipo");

async function requisicao(url, opcoes = {}) {
    const resposta = await fetch(`${API_URL}${url}`, opcoes);
    const dados = await resposta.json();

    if (!resposta.ok) {
        throw new Error(dados.mensagem || "Erro na operação.");
    }

    return dados;
}

function enviarJson(url, metodo, corpo) {
    return requisicao(url, {
        method: metodo,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(corpo)
    });
}

function escapar(texto) {
    return String(texto ?? "").replace(/[&<>"']/g, caractere => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[caractere]);
}

function formatarData(iso) {
    const [ano, mes, dia] = String(iso || "").split("-");
    return ano && mes && dia ? `${dia}/${mes}/${ano}` : String(iso || "");
}

function notificar(mensagem) {
    const notificacao = document.getElementById("notificacao");

    if (!notificacao) {
        alert(mensagem);
        return;
    }

    notificacao.textContent = mensagem;
    notificacao.classList.add("mostrar");

    setTimeout(() => notificacao.classList.remove("mostrar"), 3000);
}
