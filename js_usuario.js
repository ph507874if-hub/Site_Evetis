
js_usuario.js
100%
// PARTE USUÁRIO - funciona em TODAS as páginas
// (modal de conta no index, páginas login/cadastro, sugestões, topo do site)
let modoLogin = false;

const modalConta = document.getElementById("modal-conta");          // só no index
const formularioConta = document.getElementById("form-conta");       // só no index
const formularioPagina = document.querySelector("[data-form-conta]"); // login.html / cadastro.html

// ---------- sessão ----------

function salvarSessao(dados) {
    localStorage.setItem("usuarioId", dados.id);
    localStorage.setItem("usuarioNome", dados.nome);
    localStorage.setItem("usuarioTipo", dados.tipo);
}

function limparSessao() {
    localStorage.removeItem("usuarioId");
    localStorage.removeItem("usuarioNome");
    localStorage.removeItem("usuarioTipo");
}

async function entrar(email, senha) {
    const dados = await enviarJson("/login", "POST", { email, senha });
    salvarSessao(dados);
    return dados;
}

async function criarConta(nome, email, senha) {
    await enviarJson("/usuarios", "POST", { nome, email, senha });
    return entrar(email, senha);   // já deixa o usuário logado
}

// ---------- topo do site ----------

function abrirConta(login = false) {
    if (!modalConta) {   // páginas sem modal vão para a página própria
        window.location.href = login ? "login.html" : "cadastro.html";
        return;
    }

    modoLogin = login;

    document.getElementById("titulo-conta").textContent =
        login ? "Entrar na conta" : "Criar conta";
    document.getElementById("enviar-conta").textContent =
        login ? "Entrar" : "Criar conta";
    document.getElementById("campo-nome").style.display =
        login ? "none" : "block";
    document.getElementById("nome").required = !login;
    document.getElementById("senha").autocomplete =
        login ? "current-password" : "new-password";
    document.getElementById("alternar-conta").textContent =
        login ? "Criar uma conta" : "Já tenho conta";
    document.getElementById("mensagem-conta").textContent =
        login
            ? "Informe seu e-mail e sua senha."
            : "Preencha os dados para criar sua conta.";

    modalConta.showModal();
}

function atualizarUsuario() {
    const area = document.getElementById("area-usuario");

    if (!area) {
        return;
    }

    if (!usuarioId()) {
        if (modalConta) {
            area.innerHTML = `
                <button id="btn-login" class="btn btn-outline" type="button">Entrar</button>
                <button id="btn-cadastro" class="btn btn-primary" type="button">Criar conta</button>
            `;
            document.getElementById("btn-login").onclick = () => abrirConta(true);
            document.getElementById("btn-cadastro").onclick = () => abrirConta(false);
        } else {
            area.innerHTML = `
                <a href="login.html" class="btn btn-outline">Entrar</a>
                <a href="cadastro.html" class="btn btn-primary">Criar conta</a>
            `;
        }
        return;
    }

    area.innerHTML = `
        <span>Olá, ${escapar(usuarioNome())}</span>
        ${usuarioTipo() === "admin"
            ? '<a href="criacao_de_eventos.html" class="btn btn-primary">Criar evento</a>'
            : ""}
        <button id="btn-sair" class="btn btn-outline" type="button">Sair</button>
    `;

    document.getElementById("btn-sair").onclick = sair;
}

function sair() {
    limparSessao();

    if (!modalConta) {
        window.location.href = "index.html";
        return;
    }

    atualizarUsuario();
    if (typeof carregarInscricoes === "function") {
        carregarInscricoes();   // vem de js_site.js
    }
    notificar("Você saiu da sua conta.");
}

// ---------- modal de conta (index) ----------

if (modalConta && formularioConta) {
    document.getElementById("fechar-conta").onclick = () => modalConta.close();
    document.getElementById("alternar-conta").onclick = () => abrirConta(!modoLogin);

    document.querySelectorAll(".mostrar-senha").forEach(botao => {
        botao.addEventListener("click", () => {
            const campo = document.getElementById(botao.dataset.alvo);
            const mostrar = campo.type === "password";

            campo.type = mostrar ? "text" : "password";
            botao.textContent = mostrar ? "Ocultar" : "Mostrar";
        });
    });

    formularioConta.addEventListener("submit", async event => {
        event.preventDefault();

        const nome = document.getElementById("nome").value.trim();
        const email = document.getElementById("email").value.trim();
        const senha = document.getElementById("senha").value;
        const mensagem = document.getElementById("mensagem-conta");
        const botao = document.getElementById("enviar-conta");

        botao.disabled = true;
        mensagem.textContent = "Processando...";

        try {
            if (modoLogin) {
                await entrar(email, senha);
            } else {
                await criarConta(nome, email, senha);
            }

            formularioConta.reset();
            modalConta.close();
            atualizarUsuario();
            if (typeof carregarInscricoes === "function") {
                carregarInscricoes();
            }
            notificar(modoLogin ? "Login realizado com sucesso!" : "Conta criada! Você já está logado.");
        } catch (erro) {
            mensagem.textContent = erro.message;
        } finally {
            botao.disabled = false;
        }
    });
}

// ---------- páginas login.html e cadastro.html ----------

if (formularioPagina) {
    const ehCadastro = Boolean(formularioPagina.elements.nome);

    formularioPagina.addEventListener("submit", async event => {
        event.preventDefault();

        const email = formularioPagina.elements.email.value.trim();
        const senha = formularioPagina.elements.senha.value;
        const aviso = document.querySelector(".conta-aviso");
        const botao = formularioPagina.querySelector('button[type="submit"]');

        aviso.textContent = "Processando...";
        botao.disabled = true;

        try {
            if (ehCadastro) {
                await criarConta(formularioPagina.elements.nome.value.trim(), email, senha);
            } else {
                await entrar(email, senha);
            }

            aviso.textContent = "Tudo certo! Redirecionando...";
            setTimeout(() => { window.location.href = "index.html"; }, 700);
        } catch (erro) {
            aviso.textContent = erro.message;
            botao.disabled = false;
        }
    });
}

// ---------- sugestões / reclamações (sugestoes.html) ----------

const formularioSugestao = document.getElementById("form-sugestao");

if (formularioSugestao) {
    formularioSugestao.addEventListener("submit", async event => {
        event.preventDefault();

        const status = document.getElementById("status-sugestao");
        const botao = formularioSugestao.querySelector("button[type='submit'], button:not([type])");

        status.textContent = "Enviando mensagem...";
        botao.disabled = true;

        try {
            const dados = await enviarJson("/sugestoes", "POST", {
                tipo: formularioSugestao.elements.tipo.value,
                categoria: formularioSugestao.elements.categoria.value,
                mensagem: formularioSugestao.elements.mensagem.value.trim(),
                usuario_id: usuarioId() ? Number(usuarioId()) : null
            });

            formularioSugestao.reset();
            status.textContent = dados.mensagem;
        } catch (erro) {
            status.textContent = erro.message;
        } finally {
            botao.disabled = false;
        }
    });
}

atualizarUsuario();
Exibindo modelos_usuario.py…