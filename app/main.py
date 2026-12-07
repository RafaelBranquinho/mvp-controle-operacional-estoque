from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from app.api.routes import router
from app.models.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Sistema de Automacao e Controle Operacional - MVP")
app.include_router(router)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def painel_operacional():
    return HTMLResponse(content="""<!DOCTYPE html>
<html lang="pt">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Controle Operacional de Estoque - MVP</title>
  <style>
    :root {
      --bg: #f4f6f9;
      --card: #ffffff;
      --text: #111827;
      --muted: #374151;
      --primary: #0f4c81;
      --primary-text: #ffffff;
      --border: #cbd5e1;
      --font-scale: 1;
    }
    body.high-contrast {
      --bg: #000000;
      --card: #121212;
      --text: #ffffff;
      --muted: #ffe600;
      --primary: #ffe600;
      --primary-text: #000000;
      --border: #ffffff;
    }
    body {
      margin: 0;
      padding: 24px;
      font-family: Arial, sans-serif;
      font-size: calc(16px * var(--font-scale));
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }
    .container { max-width: 960px; margin: 0 auto; }
    .toolbar, .card {
      background: var(--card);
      border: 2px solid var(--border);
      border-radius: 8px;
      padding: 16px;
      margin-bottom: 18px;
    }
    .toolbar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; }
    .controls { display: flex; flex-wrap: wrap; gap: 8px; }
    button {
      background: var(--primary);
      color: var(--primary-text);
      border: 2px solid var(--border);
      border-radius: 6px;
      padding: 8px 14px;
      font-size: inherit;
      font-weight: bold;
      cursor: pointer;
    }
    button:focus, input:focus, select:focus {
      outline: 3px solid #ff9900;
      outline-offset: 2px;
    }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; }
    label { display: block; margin-top: 10px; font-weight: bold; }
    input, select {
      width: 100%;
      box-sizing: border-box;
      padding: 8px;
      margin-top: 4px;
      font-size: inherit;
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 4px;
    }
    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    th, td { border: 1px solid var(--border); padding: 10px; text-align: left; }
    .status { margin-top: 10px; font-weight: bold; color: var(--muted); }
  </style>
</head>
<body>
  <div class="container">
    <header class="toolbar" role="region" aria-label="Barra de Acessibilidade">
      <div>
        <h1 style="margin:0;">Controle Operacional de Estoque (MVP)</h1>
        <small>ODS 8 (Trabalho Decente e Crescimento Economico) e ODS 12 (Consumo e Producao Responsaveis)</small>
      </div>
      <div class="controls">
        <button type="button" id="btnContrast" aria-pressed="false">Alto Contraste: Desligado</button>
        <button type="button" id="btnFontDec" aria-label="Diminuir tamanho da fonte">A-</button>
        <button type="button" id="btnFontReset" aria-label="Restaurar tamanho da fonte">100%</button>
        <button type="button" id="btnFontInc" aria-label="Aumentar tamanho da fonte">A+</button>
      </div>
    </header>

    <div class="grid">
      <section class="card" aria-labelledby="titulo-item">
        <h2 id="titulo-item" style="margin-top:0;">1. Cadastrar Item</h2>
        <form id="formItem" action="javascript:void(0)">
          <label for="codigoItem">Codigo do Item</label>
          <input id="codigoItem" name="codigo" required placeholder="Ex: LOTE-01" />

          <label for="descItem">Descricao</label>
          <input id="descItem" name="descricao" required placeholder="Ex: Materia-Prima Operacional" />

          <label for="saldoInicial">Saldo Inicial</label>
          <input id="saldoInicial" name="saldo_inicial" type="number" min="0" value="10" required />

          <button type="submit" style="margin-top:12px;">Salvar Item</button>
        </form>
        <div id="msgItem" class="status" role="status" aria-live="polite"></div>
      </section>

      <section class="card" aria-labelledby="titulo-mov">
        <h2 id="titulo-mov" style="margin-top:0;">2. Registrar Movimentacao</h2>
        <form id="formMov" action="javascript:void(0)">
          <label for="codigoMov">Codigo do Item</label>
          <input id="codigoMov" name="codigo" required placeholder="Ex: LOTE-01" />

          <label for="tipoMov">Tipo de Movimentacao</label>
          <select id="tipoMov" name="tipo">
            <option value="ENTRADA">ENTRADA</option>
            <option value="SAIDA">SAIDA</option>
          </select>

          <label for="qtdMov">Quantidade</label>
          <input id="qtdMov" name="quantidade" type="number" min="1" value="5" required />

          <button type="submit" style="margin-top:12px;">Registrar Movimentacao</button>
        </form>
        <div id="msgMov" class="status" role="status" aria-live="polite"></div>
      </section>
    </div>

    <section class="card" aria-labelledby="titulo-lista">
      <h2 id="titulo-lista" style="margin-top:0;">Saldos em Estoque</h2>
      <button type="button" onclick="carregarItens()">Atualizar Lista</button>
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Codigo</th>
            <th>Descricao</th>
            <th>Saldo Atual</th>
          </tr>
        </thead>
        <tbody id="tabelaItens"></tbody>
      </table>
    </section>
  </div>

  <script>
    let fontScale = 1;
    const btnContrast = document.getElementById("btnContrast");
    btnContrast.addEventListener("click", () => {
      const active = document.body.classList.toggle("high-contrast");
      btnContrast.setAttribute("aria-pressed", String(active));
      btnContrast.textContent = active ? "Alto Contraste: Ligado" : "Alto Contraste: Desligado";
    });

    function aplicarFonte() {
      document.documentElement.style.setProperty("--font-scale", String(fontScale));
    }
    document.getElementById("btnFontInc").addEventListener("click", () => {
      fontScale = Math.min(1.4, +(fontScale + 0.1).toFixed(2));
      aplicarFonte();
    });
    document.getElementById("btnFontDec").addEventListener("click", () => {
      fontScale = Math.max(0.9, +(fontScale - 0.1).toFixed(2));
      aplicarFonte();
    });
    document.getElementById("btnFontReset").addEventListener("click", () => {
      fontScale = 1;
      aplicarFonte();
    });

    async function carregarItens() {
      const res = await fetch("/api/v1/itens");
      const dados = await res.json();
      const tbody = document.getElementById("tabelaItens");
      tbody.innerHTML = dados.map(i =>
        "<tr><td>" + i.id + "</td><td>" + i.codigo + "</td><td>" + i.descricao + "</td><td><strong>" + i.saldo + "</strong></td></tr>"
      ).join("");
    }

    document.getElementById("formItem").addEventListener("submit", async (e) => {
      e.preventDefault();
      const body = {
        codigo: document.getElementById("codigoItem").value,
        descricao: document.getElementById("descItem").value,
        saldo_inicial: Number(document.getElementById("saldoInicial").value)
      };
      const res = await fetch("/api/v1/itens", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
      });
      const data = await res.json();
      document.getElementById("msgItem").textContent = res.ok
        ? "Item " + data.codigo + " cadastrado com saldo " + data.saldo + "."
        : "Erro: " + data.detail;
      carregarItens();
    });

    document.getElementById("formMov").addEventListener("submit", async (e) => {
      e.preventDefault();
      const body = {
        codigo: document.getElementById("codigoMov").value,
        tipo: document.getElementById("tipoMov").value,
        quantidade: Number(document.getElementById("qtdMov").value)
      };
      const res = await fetch("/api/v1/movimentacoes", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
      });
      const data = await res.json();
      document.getElementById("msgMov").textContent = res.ok
        ? "Movimentacao registrada. Novo saldo de " + data.codigo + ": " + data.saldo_atual + "."
        : "Erro: " + data.detail;
      carregarItens();
    });

    carregarItens();
  </script>
</body>
</html>""")