# Risco de crédito – classificação de inadimplência

MVP da disciplina **Engenharia de Software para Sistemas Inteligentes**.

O projeto classifica solicitantes de crédito como **bons pagadores (0)** ou **maus pagadores (1)**, a partir de 8 atributos do dataset German Credit. Ele tem três partes: um notebook de treino (Google Colab), uma API Flask que usa o modelo treinado e um portal web para uso pela equipe.

> **Atribuição de dados:** dataset *Statlog (German Credit Data)*, Hans Hofmann, UCI Machine Learning Repository, licença CC BY 4.0. DOI: [10.24432/C5NC77](https://doi.org/10.24432/C5NC77).

---

## 1. Arquitetura

O desenho completo, em vetor, está em [`docs/arquitetura.svg`](docs/arquitetura.svg). Abaixo, a mesma visão em forma de diagrama (renderizado pelo GitHub):

```mermaid
flowchart TB
  subgraph Cliente
    colab[Google Colab<br/>treino.ipynb]
    nav[Navegador<br/>front/]
  end
  subgraph HTTP[Camada HTTP - Flask]
    rp[rotas_predicao.py]
    rs[rotas_simulacoes.py]
    rb[rotas_base.py]
  end
  subgraph Servicos[Serviços]
    sp[ServicoPredicao]
    ss[ServicoSimulacoes]
    bh[BaseHistorica]
  end
  subgraph Contratos[Interfaces]
    mp[[ModeloPreditivo]]
    rep[[RepositorioSimulacoes]]
  end
  subgraph Impl[Implementações]
    mr[ModeloRisco<br/>joblib]
    rq[RepositorioSqlite]
  end
  colab -- exporta .joblib --> mr
  nav -- JSON via HTTP --> rp & rs & rb
  rp --> sp
  rs --> ss
  rb --> bh
  ss --> sp
  sp --> mp
  ss --> rep
  mr -. implementa .-> mp
  rq -. implementa .-> rep
  bh --> csv[(german_credit.csv)]
  rq --> db[(simulacoes.db)]
```

| Componente | Responsabilidade |
|---|---|
| `MachineLearning/treino.ipynb` | Carga, pré-processamento, modelagem, otimização, avaliação e exportação do modelo. |
| `api/model/` | Pipeline treinado (`prep` + `clf`), carregado uma vez na inicialização da API. |
| `api/app.py` | Fábrica `create_app()`: monta as dependências, registra as rotas e trata erros. |
| `api/rotas_*.py` | Rotas HTTP. Leem a requisição, chamam um serviço e devolvem JSON. |
| `api/servicos.py` | Regras de negócio: predição, simulações salvas e consultas da base. |
| `api/validacao.py` | Valida a entrada da simulação contra a lista de códigos aceitos. |
| `api/modelo.py`, `api/repositorio.py`, `api/base_historica.py` | Implementações concretas: modelo joblib, SQLite e leitura do CSV. |
| `api/data/simulacoes.db` | Banco SQLite com as simulações que o usuário decidiu salvar. Criado automaticamente. |
| `front/` | Portal em HTML, CSS e JavaScript puro, com três abas: calcular, histórico e base histórica. |

### 1.1 Princípios SOLID aplicados

A API foi organizada seguindo os cinco princípios SOLID. A tabela mostra como cada um aparece no código.

| Princípio | Como foi aplicado | Onde está |
|---|---|---|
| **S**: responsabilidade única | Cada módulo tem um motivo para mudar: validação, modelo, persistência, consultas da base, regras de negócio e HTTP. | `validacao.py`, `modelo.py`, `repositorio.py`, `base_historica.py`, `servicos.py`, `rotas_*.py` |
| **O**: aberto/fechado | Uma nova rota é um novo blueprint registrado em `create_app`. Um novo banco é uma nova classe com os mesmos métodos. Nenhum serviço precisa mudar. | `app.py`, `repositorio.py` |
| **L**: substituição de Liskov | Qualquer objeto que cumpra a interface `ModeloPreditivo` substitui o modelo real sem quebrar a API. Isso é testado com um modelo falso. | `modelo.py`, `tests/test_api.py` |
| **I**: segregação de interfaces | As interfaces são pequenas. `ModeloPreditivo` tem um método. `RepositorioSimulacoes` tem três. Quem só calcula risco não depende do banco. | `modelo.py`, `repositorio.py` |
| **D**: inversão de dependência | Os serviços recebem o modelo e o repositório pelo construtor. `create_app` monta as implementações, e os testes injetam um banco temporário e um modelo falso. | `servicos.py`, `app.py` |

Efeitos colaterais da refatoração, verificados comparando as respostas da versão anterior com a atual em 17 requisições diferentes (status e corpo JSON iguais):

- Os erros de validação e de base são convertidos em respostas JSON em um único lugar, o tratador de erros de `app.py`.
- O modo de depuração do Flask agora fica **desligado por padrão**. Ele só é ligado com `FLASK_DEBUG=1`.

**Decisões de arquitetura**

- O **pipeline completo** (codificação, padronização e modelo) é salvo em um único arquivo. A API envia os valores originais, e a transformação é a mesma do treino.
- A API e o portal estão no mesmo servidor, então não há problemas de CORS.
- O histórico só é gravado quando o usuário clica em "Salvar no histórico". Cada registro guarda a data e todos os dados usados no cálculo.

---

## 2. Estrutura do projeto

```
mvp-risco-credito/
├── README.md
├── docs/
│   └── arquitetura.svg         # desenho de arquitetura
├── requirements.txt
├── pytest.ini
├── .gitignore
├── MachineLearning/
│   ├── treino.ipynb            # notebook de treino (executar no Colab)
│   ├── README.md
│   └── data/
│       └── german_credit.csv   # cópia local do dataset (a API lê daqui)
├── api/
│   ├── app.py                  # create_app(): monta a aplicação
│   ├── configuracao.py         # caminhos e parâmetros de negócio
│   ├── erros.py                # ErroRequisicao (status e corpo JSON)
│   ├── validacao.py            # valida a entrada da simulação
│   ├── modelo.py               # ModeloPreditivo (interface) e ModeloRisco (joblib)
│   ├── servicos.py             # ServicoPredicao, ServicoSimulacoes e Servicos
│   ├── repositorio.py          # RepositorioSimulacoes (interface) e RepositorioSqlite
│   ├── base_historica.py       # consultas sobre a base histórica
│   ├── rotas_comum.py          # utilitários compartilhados pelas rotas
│   ├── rotas_predicao.py       # POST /api/predict
│   ├── rotas_simulacoes.py     # /api/simulacoes
│   ├── rotas_base.py           # /api/base/*
│   ├── model/
│   │   └── modelo_risco_credito.joblib
│   ├── data/                   # criado na primeira execução (SQLite)
│   └── tests/
│       ├── test_api.py         # 17 testes com o cliente de teste do Flask
│       └── test_api_servidor.py # 12 testes com servidor HTTP real
└── front/
    ├── index.html
    ├── css/style.css
    └── js/                     # comum.js, simulacao.js, historico.js, base.js, app.js
```

---

## 3. Requisitos técnicos

**Para o notebook (Colab)**

- Navegador e conta Google.
- Conexão com a internet, porque o CSV é lido do GitHub.
- CPU padrão do Colab. Não é preciso GPU.
- Bibliotecas já instaladas no Colab: `scikit-learn`, `pandas`, `numpy`, `matplotlib` e `joblib`.

**Para a aplicação local**

- Python **3.12** ou **3.13**. O projeto foi testado com Python 3.12.10 no Windows.
- Versão do scikit-learn: **1.6.1**, fixada em `requirements.txt`. Esta é a versão do modelo que está em `api/model/`.
- Demais dependências em `requirements.txt`: `flask`, `pandas`, `joblib`, `pytest`.
- Navegador moderno (Chrome, Edge ou Firefox).

> **Atenção à versão do scikit-learn.** Um modelo salvo com uma versão só carrega em uma versão compatível. A seção 1 do notebook imprime a versão usada no Colab. Se você exportar um novo modelo a partir do Colab para usá-lo na API, alinhe a versão em `requirements.txt` com a impressa e rode os testes de novo.

---

## 4. Como o professor valida o notebook no Colab

O notebook deve rodar do início ao fim, sem erros, em um ambiente limpo.

**Passo a passo**

1. Abra o notebook `MachineLearning/treino.ipynb` no Colab. Pode ser pelo link do repositório ou em **Arquivo → Fazer upload de notebook**.
2. Reinicie o ambiente para garantir um estado limpo: **Ambiente de execução → Redefinir ambiente de execução**.
3. Execute tudo: **Ambiente de execução → Executar tudo**.
4. Aguarde cerca de 1 a 2 minutos. Nenhuma célula deve parar com erro (mensagem vermelha).
5. Confira os resultados esperados, seção por seção:

| Seção | O que deve aparecer |
|---|---|
| 1. Preparação | Versões do scikit-learn e do pandas. |
| 2. Carga | `Linhas e colunas: (1000, 21)` e as 5 primeiras linhas. |
| 3. Exploração | Nenhum valor nulo. 700 bons e 300 maus. |
| 5. Holdout | Treino com 800 linhas e teste com 200. Proporção de maus de 0,3 nos dois. |
| 6. Transformação | 8 atributos viram 32 colunas após a codificação e a padronização. |
| 8. Modelagem | Tabela com ROC AUC, acurácia, precisão, recall, F1 e desvio para os 5 modelos. |
| 9. Otimização | Uma linha por modelo com o melhor ROC AUC na validação e os hiperparâmetros escolhidos. |
| 10. Avaliação | Tabela de métricas no teste e contagem de acertos e erros de cada modelo. |
| 11. Comparação | Dois gráficos: curvas ROC e barras de validação x teste. |
| 12. Modelo monotônico | `ROC AUC no teste` e as probabilidades ao variar emprego, prazo e valor. |
| 13. Exportação | `Modelo exportado: HistGradientBoosting com restrições de monotonicidade` e a mensagem de arquivo salvo. |
| 14. Teste do modelo | `Idênticas: True` e as etapas `['prep', 'clf']`. |

**Valores de referência** (execução de controle, com scikit-learn 1.9.1):

- Validação cruzada, após otimização: SVM 0,792, modelo monotônico 0,788, Naive Bayes 0,772, regressão logística 0,770, KNN 0,766 e árvore 0,729.
- Teste (ROC AUC): regressão logística 0,817, Naive Bayes 0,801, SVM 0,797, modelo monotônico 0,783, KNN 0,779 e árvore 0,732.

Pequenas diferenças são esperadas entre versões do scikit-learn. A ordem geral dos resultados deve se manter. A semente fixa (`SEED = 42`) faz com que, na mesma versão, os números sejam sempre os mesmos.

**Se o GitHub estiver indisponível:** faça o upload do arquivo `german_credit.csv` no painel de arquivos do Colab e troque a variável `URL` na seção 2 por `"german_credit.csv"`.

---

## 5. Como executar a aplicação localmente

Na pasta `mvp-risco-credito`:

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
python api\app.py
```

**Linux ou macOS**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest
python api/app.py
```

Depois de iniciar, abra `http://127.0.0.1:5000/` no navegador.

O modo de depuração do Flask vem desligado. Para ligá-lo localmente, use `FLASK_DEBUG=1 python api/app.py`. Não deixe o modo de depuração ligado em um ambiente exposto à rede.

Ao final, `python -m pytest` deve mostrar `29 passed`. Os testes do PyTest verificam os endpoints da API, o histórico de simulações e a base histórica. Eles criam um banco SQLite temporário, então não alteram o histórico real.

---

## 6. Portal

- **Calcular risco:** preencha os dados do solicitante e calcule. O resultado mostra a probabilidade de inadimplência e a classificação. O botão **Salvar no histórico** só fica disponível depois do cálculo.
- **Histórico:** cada simulação salva aparece como um cartão, com data, todos os dados usados e a probabilidade.
- **Base histórica:** resumo do dataset, taxa de maus pagadores por categoria, distribuição de valor, prazo e idade, e uma tabela da base com filtros e paginação.

O portal não tem login. Quem tiver acesso ao endereço do servidor pode ver o histórico. Use o projeto em rede local ou em ambiente controlado.

---

## 7. Endpoints da API

| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Portal web. |
| GET | `/health` | Verificação de funcionamento. |
| POST | `/api/predict` | Calcula a probabilidade sem salvar. |
| POST | `/api/simulacoes` | Calcula e salva a simulação no histórico. |
| GET | `/api/simulacoes?limite=N` | Lista as simulações salvas, da mais recente. |
| GET | `/api/simulacoes/<id>` | Detalha uma simulação salva. |
| GET | `/api/base/resumo` | Totais de bons e maus pagadores. |
| GET | `/api/base/taxas?campo=` | Taxa de maus pagadores por categoria. |
| GET | `/api/base/distribuicao?campo=&faixas=` | Distribuição de um atributo numérico por classe. |
| GET | `/api/base/registros` | Registros da base com filtros e paginação. |

Exemplo de corpo para `POST /api/predict`:

```json
{
  "status_checking_account": "A11",
  "duration_months": 24,
  "credit_history": "A32",
  "purpose": "A43",
  "credit_amount": 5000,
  "savings_account": "A61",
  "employment_since": "A73",
  "age": 35
}
```

---

## 8. Atendimento ao item 2 do enunciado

| Exigência | Onde está no notebook |
|---|---|
| Carga dos dados | Seções 2 e 3 |
| Separação entre treino e teste (*holdout*) | Seção 5 |
| Transformação dos dados (normalização e padronização) | Seção 6 |
| Modelagem com KNN, árvore de classificação, Naive Bayes e SVM | Seção 8 |
| Otimização de hiperparâmetros | Seção 9 |
| Avaliação e comparação dos modelos | Seções 10 e 11 |
| Modelo com restrições de monotonicidade (lógica previsível) | Seção 12 |
| Exportação do modelo resultante | Seções 13 e 14 |
| Uso de validação cruzada (recomendado) | Seção 7, usada nas seções 8 e 9 |
| Uso de pipelines (recomendado) | Seção 6, função `criar_pipeline` |

---

## 9. Principais achados

- **Os algoritmos têm desempenho próximo.** Na validação cruzada, SVM, modelo monotônico, Naive Bayes, regressão logística e KNN ficam entre 0,766 e 0,792. A árvore de decisão foi a mais fraca, com 0,729.
- **O modelo exportado tem restrições de monotonicidade** em emprego, prazo e valor: o risco sobe com prazo e valor e cai com mais tempo no emprego. Custa cerca de 0,004 de ROC AUC na validação cruzada em relação ao SVM.
- **Restringir conta e histórico na direção intuitiva derrubou a ROC AUC para cerca de 0,70.** Por isso essas variáveis ficaram livres, e seus efeitos seguem os dados.
- **Os resultados contraintuitivos vêm dos dados.** Solicitantes sem conta corrente têm 11,7% de maus pagadores, contra 22% dos que têm mais de 200 DM. Conta crítica tem 17%. Esses padrões podem refletir viés de seleção, pois a base contém apenas empréstimos aprovados.

---

## 10. Pontos de atenção e limitações

- **As diferenças entre os melhores modelos estão dentro da margem de erro.** O teste tem apenas 60 maus pagadores, e o desvio-padrão da ROC AUC entre as partições é de cerca de 0,04. O modelo monotônico foi escolhido por exigência de lógica previsível, e não pelo resultado do teste. No teste, ele fica abaixo da regressão logística e do SVM.
- **O limiar de 0,5 precisa refletir o custo dos erros.** Com esse limiar, o modelo monotônico detecta 68% dos maus pagadores no teste, com precisão de 50%. A regressão logística detecta 78%, e o SVM, 45%. Essa é uma decisão de negócio.
- **Atributos sensíveis foram excluídos** (`personal_status_sex` e `foreign_worker`). Isso evita discriminação por sexo ou nacionalidade, mas pode reduzir um pouco o desempenho. A decisão deve constar na documentação de uso.
- **A base é antiga e pequena.** Os dados são de 1994, com 1000 registros, em marco alemão. Um uso real exigiria dados atuais e validação em produção.
- **Não há autenticação no portal,** e o histórico contém dados financeiros de solicitantes. Para uso fora de um ambiente controlado, é preciso adicionar login e tratar esses dados conforme a LGPD.
- **O arquivo em `api/model/` precisa ser o exportado pela versão atual do notebook,** com restrições de monotonicidade (seção 13 do notebook). Para conferir, o `monotonic_cst` do classificador não pode ser `None`. A versão do scikit-learn usada na exportação deve ser a mesma de `requirements.txt`.
- **A API não lê mais as categorias do modelo.** Os códigos válidos estão fixos em `api/app.py`, o que evita depender da estrutura interna do pipeline.

---

## 11. Referências

- Hofmann, H. (1994). *Statlog (German Credit Data)*. UCI Machine Learning Repository. https://doi.org/10.24432/C5NC77
- UCI Machine Learning Repository, dataset 144: https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data
- Documentação do scikit-learn: https://scikit-learn.org/stable/
