# Histórico editado

O histórico do Git deste repositório foi editado antes da publicação, com o `git filter-repo`, em três passadas. A retirada do material reservado do ASA teve duas passadas, a 1ª e a 3ª. A 2ª passada tirou os arquivos de desenvolvimento. Este arquivo diz o que saiu, o que mudou e o que ficou igual.

## O que ficou igual

- As datas de autor e de commit de todos os commits que ficaram.
- O autor e as mensagens dos commits, com duas exceções, descritas abaixo.
- As três tags: nome, data e mensagem. Cada uma aponta para o commit publicado que corresponde ao original.
- O conteúdo dos 13 contratos de evidência (`methodology/*/a3-*-config.json`). O SHA-256 de cada um é igual ao do original em todos os commits em que ele aparece.
- Os arquivos que ficaram no histórico. Em cada commit, eles têm o mesmo conteúdo do original. A exceção são os trechos trocados nas duas passadas do ASA.

## O que mudou

Os hashes dos commits mudaram. Os manifestos das rodadas gravam os hashes de antes da edição. Para achar o commit publicado, use as tabelas abaixo.

## 1ª passada: material reservado do ASA

O ASA (Ambiente de Simulação Aeroespacial) é um ambiente de acesso restrito. Esta passada tirou do histórico:

- as pastas `asa/` e `tests/asa/`, com as ferramentas e os testes usados para rodar as rodadas no ASA;
- um roteiro de execução das rodadas no ASA.

Em 6 arquivos de documentação e em 1 mensagem de commit, os trechos reservados foram trocados por "[reservado: ASA]". São identificadores, custos e versões do serviço. O resto do texto desses arquivos não mudou. Um dos 6, um documento interno de decisão, saiu depois, na 2ª passada.

Sete commits só mexiam nesse material. Eles ficaram vazios e saíram.

## 2ª passada: arquivos de desenvolvimento

Esta passada tirou do histórico os arquivos usados só durante o desenvolvimento:

- documentos internos de decisões, de planejamento e de análise;
- planos e registros de QA;
- configurações de ferramentas de desenvolvimento.

Ficou no histórico só isto:

| O quê | Caminho |
|---|---|
| Código e testes | `src/`, `tests/` |
| Estudos de exemplo | `examples/` |
| Reprodução do artigo SIGE 2026 | `repro/` |
| Contratos de evidência, pilotos e glossário | `methodology/` (e o nome antigo `metodology/`) |
| Metodologia | `docs/metodologia-experimental-v0.3.md`, `docs/metodologia-experimental-v1.0.md` |
| Configuração do projeto | `pyproject.toml`, `uv.lock`, `.python-version`, `.gitignore`, `.gitattributes`, `.streamlit/` |
| Apresentação | `README.md` |

A v0.3 da metodologia ficou porque as rodadas da dissertação foram congeladas sob ela. Depois ela saiu da versão atual e continua no histórico.

Cinquenta e sete commits só mexiam nos arquivos que saíram. Eles ficaram vazios e saíram. Uma mensagem de commit citava o hash de outro commit. O `git filter-repo` trocou esse hash pelo novo.

## 3ª passada: segunda retirada do material do ASA

Esta passada mexeu só em 3 arquivos de documentação, que estão no histórico e não na versão final: `methodology/haltsim-asa-comparison.md`, `methodology/air-engagement/a4-rodada-final.md` e `methodology/radar-detection/a4-rodada-final.md`. Trechos que ainda descreviam o serviço foram trocados por "[reservado: ASA]":

- os valores cobrados pelo serviço (processamento, armazenamento e banco de dados);
- nomes da interface do cliente do serviço;
- nomes da infraestrutura de acesso;
- a identificação dos executores usados nas rodadas.

Os nomes das colunas das tabelas ficaram, e as tabelas continuam legíveis. A hipótese da réplica e a regra de concordância não mudaram. Nenhum outro arquivo mudou, nenhum commit ficou vazio e nenhuma mensagem mudou. Os commits anteriores a 30/10/2026 mantiveram o hash da 2ª passada.

## Commits novos

Os últimos commits do ramo `main` preparam a publicação: textos, código sem referências internas, licença e este arquivo. Os primeiros deles foram feitos antes da 3ª passada, que só mudou o hash deles.

## Commits que saíram

Um commit que saiu não tem hash publicado. As tabelas dão, no lugar dele, o commit publicado equivalente: o mais próximo antes dele, na linha do primeiro pai. Nos arquivos que ficaram, o equivalente tem o mesmo conteúdo do commit que saiu.

## Commits citados na dissertação e nos manifestos

| Original | Publicado | Data do commit | Onde é citado |
|---|---|---|---|
| `691383b` | `1d4e6a5` | 2026-10-30 15:04:54 | Tabela C.2 (rodadas finais), Cap. 3, Cap. 4, Cap. 5, Ap. G, figura da arquitetura; manifestos das 4 rodadas finais |
| `a4ed975` | `e1fb88a` | 2026-11-06 10:17:26 | Tabela C.2 (replicações) |
| `a5b179e` | `0f52328` | 2026-11-06 10:17:26 | Cap. 5; manifestos das 8 replicações |
| `71a6b12` | `4564d75` | 2026-10-30 10:09:41 | Ap. C, frase abaixo da Tabela C.2 |
| `82e0e2d` | `d43015c` | 2026-10-30 18:00:11 | manifestos da avaliação por replay |
| `ab8573b` | `2aecefc` | 2026-10-30 15:00:04 | manifestos das referências das rodadas finais |
| `7a6e3be` | `7216ecf` | 2026-10-20 15:13:19 | Cap. 3, figura da arquitetura; tag a3-campanha-principal-congelado; manifesto da campanha de 20/10 |
| `7e59409` | `1d4e6a5` (equivalente; o original saiu na 1ª passada) | 2026-10-30 16:54:35 | manifesto da avaliação do combustível |
| `c94511d` | `23330d0` (equivalente; o original saiu na 2ª passada) | 2026-11-06 09:30:03 | manifestos do teste de equivalência paralela |
| `2ab7d83` | `b724592` (equivalente; o original saiu na 2ª passada) | 2026-10-20 14:52:31 | Cap. 5, Ap. F |
| `0dbea42` | `d87eaba` (equivalente; o original saiu na 2ª passada) | 2026-10-19 13:56:48 | Cap. 4 |
| `02608f5` | `ff1bcf2` | 2026-10-19 15:45:28 | Cap. 5 |
| `dbb6bbe` | `0b505dc` | 2026-11-23 10:20:03 | tag v1.0 (HEAD da develop no original) |

| Tag | Original | Publicado |
|---|---|---|
| `a3-campanha-principal-congelado` | `7a6e3be` | `7216ecf` |
| `sige-2026-publicado` | `61ff07b` | `d6df969` |
| `v1.0` | `dbb6bbe` | `0b505dc` |

## Tabela completa

O arquivo [`HISTORICO-EDITADO-commits.csv`](HISTORICO-EDITADO-commits.csv) tem os 277 commits do histórico original, com o hash completo. Colunas:

- `original`: o hash no histórico original;
- `publicado`: o hash publicado. Para um commit que saiu, o hash do equivalente.
