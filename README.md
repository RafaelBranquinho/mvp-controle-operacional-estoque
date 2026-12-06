# Sistema de Automação e Controle Operacional (MVP)

MVP desenvolvido para mitigar o controle manual de estoque em pequenos empreendimentos, com foco na rotina do encarregado de operações.

## Stack e Arquitetura
- **Arquitetura:** Monolítica em camadas
- **Backend / API:** Python + FastAPI
- **ORM / Persistência:** SQLAlchemy + SQLite
- **Segurança:** Boas práticas alinhadas ao OWASP Top 10 (consultas parametrizadas, validação no servidor, hash seguro de senhas com bcrypt e controle de sessão)

## Escopo Inicial do MVP
- **RF01:** Cadastro de itens de estoque
- **RF02:** Registro de entradas e saídas de mercadorias com atualização de saldo
- **RF03:** Consulta de itens e saldos atualizados
- **RF04 (Desejável):** Relatórios resumidos do histórico de movimentações por período

## Como Executar Localmente
1. Instale as dependencias: pip install -r requirements.txt
2. Inicie a aplicacao: uvicorn app.main:app --reload
3. Rode os testes: pytest

## Revisao Tecnica do MVP
- Separacao entre camadas de API (FastAPI), servicos de regra de negocio e persistencia (SQLAlchemy/SQLite).
- Validacao estrita de dados de entrada com Pydantic e tratamento de erros HTTP.
