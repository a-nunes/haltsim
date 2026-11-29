# Histórico editado

O histórico do Git deste repositório foi editado antes da publicação. Foram duas edições, feitas com o `git filter-repo`. Este arquivo diz o que saiu, o que mudou e o que ficou igual.

## O que ficou igual

- As datas de autor e de commit de todos os commits que ficaram.
- O autor e as mensagens dos commits, com duas exceções, descritas abaixo.
- As três tags. Cada uma aponta para o commit publicado que corresponde ao original, com a mesma data e a mesma mensagem.
- O conteúdo dos 13 contratos de evidência (`methodology/*/a3-*-config.json`). O SHA-256 de cada um é igual ao do original em todos os commits em que ele aparece.
- Os arquivos que ficaram no histórico. Em cada commit, eles têm o mesmo conteúdo do original. A exceção são os trechos trocados na 1ª edição.

## O que mudou

Os hashes dos commits mudaram. Os manifestos das rodadas gravam os hashes de antes da edição. Para achar o commit publicado, use as tabelas abaixo.

## 1ª edição: material reservado do ASA

O ASA (Ambiente de Simulação Aeroespacial) é um ambiente de acesso restrito. Esta edição tirou do histórico:

- as pastas `asa/` e `tests/asa/`, com as ferramentas e os testes usados para rodar as rodadas no ASA;
- um roteiro de execução das rodadas no ASA.

Em 6 arquivos de documentação e em 1 mensagem de commit, os trechos reservados foram trocados por "[reservado: ASA]". São identificadores, custos e versões do serviço. O resto do texto desses arquivos não mudou. Um dos 6, um documento interno de decisão, saiu depois, na 2ª edição.

Sete commits só mexiam nesse material. Eles ficaram vazios e saíram.

## 2ª edição: arquivos de desenvolvimento

Esta edição tirou do histórico os arquivos usados só durante o desenvolvimento:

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

A v0.3 da metodologia ficou porque as rodadas da dissertação foram congeladas sob ela.

Cinquenta e sete commits só mexiam nos arquivos que saíram. Eles ficaram vazios e saíram. Uma mensagem de commit citava o hash de outro commit. O `git filter-repo` trocou esse hash pelo novo.

Os commits do topo da branch `develop` foram feitos depois das duas edições, para preparar a publicação.

## Commits que saíram

Um commit que saiu não tem hash publicado. As tabelas dão, no lugar dele, o commit publicado equivalente: o mais próximo antes dele, na linha do primeiro pai. Nos arquivos que ficaram, o equivalente tem o mesmo conteúdo do commit que saiu.

## Commits citados na dissertação e nos manifestos

| Original | Publicado | Data do commit | Onde é citado |
|---|---|---|---|
| `691383b` | `e563481` | 2026-10-30 15:04:54 | Tabela C.2 (rodadas finais), Cap. 3, Cap. 4, Cap. 5, Ap. G, figura da arquitetura; manifestos das 4 rodadas finais |
| `a4ed975` | `0648c69` | 2026-11-06 10:17:26 | Tabela C.2 (replicações) |
| `a5b179e` | `196cd77` | 2026-11-06 10:17:26 | Cap. 5; manifestos das 8 replicações |
| `71a6b12` | `7bdee9b` | 2026-10-30 10:09:41 | Ap. C, frase abaixo da Tabela C.2 |
| `82e0e2d` | `7785632` | 2026-10-30 18:00:11 | manifestos da avaliação por replay |
| `ab8573b` | `5ceb341` | 2026-10-30 15:00:04 | manifestos das referências das rodadas finais |
| `7a6e3be` | `7216ecf` | 2026-10-20 15:13:19 | Cap. 3, figura da arquitetura; tag a3-campanha-principal-congelado; manifesto da campanha de 20/10 |
| `7e59409` | `e563481` (equivalente; o original saiu na 1ª edição) | 2026-10-30 16:54:35 | manifesto da avaliação do combustível |
| `c94511d` | `1dd554a` (equivalente; o original saiu na 2ª edição) | 2026-11-06 09:30:03 | manifestos do teste de equivalência paralela |
| `2ab7d83` | `b724592` (equivalente; o original saiu na 2ª edição) | 2026-10-20 14:52:31 | Cap. 5, Ap. F |
| `0dbea42` | `d87eaba` (equivalente; o original saiu na 2ª edição) | 2026-10-19 13:56:48 | Cap. 4 |
| `02608f5` | `ff1bcf2` | 2026-10-19 15:45:28 | Cap. 5 |
| `dbb6bbe` | `c1ad2eb` | 2026-11-23 10:20:03 | tag v1.0 (HEAD da develop no original) |

| Tag | Original | Publicado |
|---|---|---|
| `a3-campanha-principal-congelado` | `7a6e3be` | `7216ecf` |
| `sige-2026-publicado` | `61ff07b` | `d6df969` |
| `v1.0` | `dbb6bbe` | `c1ad2eb` |

## Tabela completa

O arquivo [`HISTORICO-EDITADO-commits.csv`](HISTORICO-EDITADO-commits.csv) tem os 277 commits do histórico original, com o hash completo. Colunas:

- `original`: o hash no histórico original;
- `publicado`: o hash publicado. Para um commit que saiu, o hash do equivalente.
