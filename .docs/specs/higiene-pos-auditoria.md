# Higiene depois da auditoria

**Status:** Concluído
**Data:** 2026-12-09

## 1. Resumo e Objetivo
Corrigir falhas de engenharia confirmadas na auditoria do repositório, sem mudar a regra de produto que trata timeout e erro de TLS como site no ar. O valor é impedir que um pull request quebre `main`, que uma URL local seja buscada pelo CI e que a coluna Plataforma continue com a mesma grafia escrita de dois jeitos.

## 2. User Stories (Requisitos Funcionais)
* **US01:** Como mantenedor, quero que o CI rode `pytest` antes de qualquer commit automático, para que regressão não entre em `main`.
* **US02:** Como mantenedor, quero que item novo com URL local, sem esquema http(s) ou com credencial seja descartado, para que o workflow não busque alvo interno.
* **US03:** Como leitor, quero a coluna Plataforma com um nome só para cada grafia equivalente, para achar PandaPé, TeamTailor e Oracle Cloud sem variação.
* **US04:** Como mantenedor, quero a instalação do CI limitada ao que o código importa, para não carregar o stack de Jupyter.

## 3. Regras de Negócio e Casos de Falha (Edge Cases)
* **Regra 01:** `validate_url` aceita só `http` e `https`, com host, sem usuário ou senha na URL. Rejeita localhost, sufixos `.local`, `.localhost` e `.internal`, IP de loopback, privado, link-local, multicast, reservado, não especificado, IPv4 mapeado em IPv6 e a faixa `100.64.0.0/10`. Formas abreviadas, octais, hexadecimais e com percent-encoding do mesmo IP também são rejeitadas.
* **Regra 02:** Item de `new_items.csv` sem nome, sem segmento reconhecido, sem plataforma ou com URL rejeitada é ignorado com aviso. Os demais itens do lote seguem. O arquivo de entrada termina só com o cabeçalho.
* **Regra 03:** Segmento que já é uma das 12 macros é mantido. Segmento presente em `EXACT_MAP` é convertido por `canonical_segment`. Qualquer outro segmento é rejeitado.
* **Regra 04:** Grafias `PandaPe`, `Teamtailor`, `OracleCloud`, `Solides`, `Infojobs` e `Inhire` são gravadas como `PandaPé`, `TeamTailor`, `Oracle Cloud`, `Sólides`, `InfoJobs` e `InHire`. Outros nomes de plataforma permanecem como estão.
* **Regra 05:** A tabela do README escapa `|` e quebra de linha nas células, e troca parênteses da URL por `%28` e `%29`.
* **Regra 06:** `verify_websites_concurrent` usa uma sessão HTTP por worker. A sessão não é compartilhada entre threads e é fechada ao fim. URL rejeitada por `validate_url` não gera requisição.
* **Regra 07:** Redirecionamento para URL rejeitada por `validate_url` interrompe a verificação dessa URL.
* **Regra 08:** `expand_large_companies_br.py` e `fix_vagas_urls_guesser.py` chamam `requests` com `verify=True` e uma sessão por tarefa.
* **Regra 09:** `normalize_name` remove `S/A`, `SA`, `LTDA`, `Holding`, `Grupo` e `Brasil` só quando são palavra inteira.
* **Regra 10:** Os workflows declaram permissão explícita, têm timeout, usam actions fixadas por SHA e só fazem commit automático fora de pull request, com mensagem `chore:`.
* **Regra 11:** `requirements.txt` lista só `requests`, `PyYAML`, `Unidecode`, `pytest` e as dependências transitivas desses pacotes.
* **Falha 01:** Falha ao validar um item novo não impede o restante do lote.
* **Limite 01:** Timeout e `SSLError` na verificação leve continuam classificados como sucesso, conforme [[baseline-verificacao-urls]].
* **Limite 02:** `validate_url` não resolve DNS. Um nome público que aponte para IP privado ainda pode ser buscado.

## 4. Estrutura de Dados e Componentes
* **Dados:** `src/data/input/list.csv` (só a coluna Plataforma, nas grafias da Regra 04) e o `README.md` regenerado a partir de `header.md` mais a tabela.
* **Código:** `src/py/functions/df_operations.py`, `platform_names.py`, `md_operations.py`, `file_operations.py`, `website_verification.py`, `main.py`, `scripts/segment_macro_map.py`, `scripts/scoring_utils.py`, `scripts/expand_large_companies_br.py`, `scripts/fix_vagas_urls_guesser.py`.
* **CI:** `.github/workflows/verify-and-update-list.yml` e `expand-large-companies.yml`.
* **Testes:** `tests/test_df_operations.py`, `tests/test_main.py`, `tests/test_md_operations.py`, `tests/test_platform_names.py`, `tests/test_list_integrity.py`, `tests/test_scoring_utils.py`, `tests/test_expand_large_companies.py`, `tests/test_portal_verification.py`, `tests/test_website_verification.py`, `tests/test_fix_vagas_urls_guesser.py`, `tests/test_segment_macro_map.py`.

## 5. Critérios de Aceite (verificáveis por teste)
* [x] CA01: Dada a URL `http://127.0.0.1` ou `http://169.254.169.254`, quando `validate_url` roda, então retorna falso.
* [x] CA02: Dado um lote com uma URL local e outra URL pública válida, quando `process_new_items` roda, então só a URL pública entra na lista.
* [x] CA03: Dado o segmento `Fintech` e a plataforma `PandaPe`, quando o item é aceito, então a lista grava `Financeiro` e `PandaPé`.
* [x] CA04: Dado um nome ou segmento com `|`, quando a tabela Markdown é gerada, então a célula contém `\|`.
* [x] CA05: Dada uma página com uma única palavra de vaga e sem termo de ação, quando `_generic_has_jobs` roda, então retorna falso.
* [x] CA06: Dado `normalize_name("Santander")`, quando a função roda, então o resultado é `santander`.
* [x] CA07: Dado `try_url`, quando a sessão é chamada, então `verify` é `True`.
* [x] CA08: Dado o `list.csv` versionado, quando a suíte roda, então não há URL duplicada, toda URL passa em `validate_url`, todo segmento está nas 12 macros, as grafias da Regra 04 não aparecem e o `README.md` é igual a `header.md` mais a tabela gerada.
* [x] CA09: `pytest -v --tb=short` passa.

## 6. Fora de Escopo
* Reclassificar timeout, `SSLError`, HTTP 403, 405, 406, 408 ou 429 como falha.
* Apagar da lista as empresas com `Status da URL` igual a `0`.
* Introduzir linter ou formatter.
* Unificar o pipeline canônico de expansão com `expand_large_companies_br.py`.
* Consultar as 1473 URLs na rede nesta entrega.
* Renomear `save_sorted_csv`.
