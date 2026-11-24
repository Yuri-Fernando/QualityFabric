# QualityFabric Analytics + Dashboard — módulo independente v2

Importador de evidências, quality gate, dashboard FastAPI, exportador HTML e CSV. Este pacote não contém a aplicação TelecomFlow. Foi concebido para importar JUnit XML/Playwright JSON/Coverage XML/k6 de outros projetos.

## Instalação

```bash
python -m pip install -e '.[dev]'
# Você precisa de um JUnit real. Exemplo: um teste já executado no projeto consumidor.
python -m qualityfabric.cli ingest --project MeuProjeto --build-id build-1 --junit /path/real-junit.xml
python tools/export_dashboard.py
python -m uvicorn apps.quality_hub.main:app --host 127.0.0.1 --port 8088
```

O HTML `reports/QualityFabric-Dashboard.html` incluído é snapshot **real do laboratório original**, não do seu sistema. Não o reutilize como prova de execução própria. A API possui apenas leitura e **não tem autenticação**: utilize somente localhost e dados sanitizados.

A pasta `tests/analytics` e `tests/ai` verifica parsers, persistência e gate usando fixtures criadas exclusivamente no teste. Execute `python -m pytest tests/analytics tests/ai -q`. O exportador depende apenas de `qualityfabric`, `apps/quality_hub/static` e `research/`, todos incluídos aqui.

Grafana/Prometheus são configurações de exemplo; o overlay Docker do projeto completo é o caminho recomendado para subi-los em conjunto.
