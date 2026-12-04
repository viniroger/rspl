# Qualificação econômico-financeira de Autoridades de Registro (AR)

Ferramenta de apoio à análise dos critérios numéricos de qualificação econômico-financeira previstos no **DOC-ICP-03, versão 7.2, Anexo II, item 3.2, alíneas b, c e d** (página 42 da numeração impressa do documento). Veja mais sobre esse DOC no post [DOC-ICP: Estrutura](https://www.monolitonimbus.com.br/doc-icp-estrutura/).

O script `qualificacao_financeira_ar.py` calcula o Retorno Sobre o Patrimônio Líquido (RSPL), consulta automaticamente a Taxa de Juros de Longo Prazo (TJLP) no Banco Central do Brasil (BCB) e verifica as alternativas de atendimento aos critérios normativos. Não substitui a análise documental nem a decisão administrativa.

## 1. Requisitos e execução

- Python 3, sem dependências externas: utiliza apenas bibliotecas da distribuição padrão (`json`, `datetime`, `decimal` e `urllib`).
- Acesso à internet para consultar a API do Banco Central.
- Balanço patrimonial e demonstrações contábeis dos exercícios exigíveis, apresentados na forma da lei.

Edite as variáveis na seção inicial do arquivo e execute, no terminal, a partir do diretório que contém o script:

```bash
python qualificacao_financeira_ar.py
```

A execução é não interativa: não há solicitação de dados pelo teclado. A cada execução, o programa imprime as variáveis a preencher e seus valores atuais. Se faltarem dados obrigatórios, informa a pendência e encerra sem calcular.

## 2. Dados de entrada

```python
ANO_BALANCO = 2025
PL_INICIAL = None
PL_FINAL = None
LUCRO_LIQUIDO = None

HISTORICO = {
    ANO_BALANCO - 4: (None, None),
    ANO_BALANCO - 3: (None, None),
    ANO_BALANCO - 2: (None, None),
    ANO_BALANCO - 1: (None, None),
}
```

| Variável | Informação a fornecer |
|---|---|
| `ANO_BALANCO` | Ano do último exercício social legalmente exigível. |
| `PL_INICIAL` | Patrimônio líquido de abertura desse exercício, em reais. |
| `PL_FINAL` | Patrimônio líquido de encerramento desse exercício, em reais. |
| `LUCRO_LIQUIDO` | Resultado líquido do exercício, em reais; negativo em caso de prejuízo. |
| `HISTORICO` | Para cada um dos quatro exercícios anteriores: tupla `(PL final, resultado líquido)`, necessária à alínea c. |

Use ponto como separador decimal, sem separadores de milhar (por exemplo, `250000.00`), e `None` para valores ainda não informados. Zero é um valor contábil, não um marcador de ausência.

O ano-base não é deduzido da data de execução. Se o último balanço exigível for de 2024, informe `ANO_BALANCO = 2024`; nesse caso, a análise da alínea c abrangerá 2020–2024. Para 2025, abrangerá 2021–2025. A exigibilidade do balanço deve ser verificada pelo responsável pela análise. O código pressupõe exercícios coincidentes com o ano civil e aceita anos completos a partir de 1995.

## 3. Fundamentação e cálculos

### 3.1. Alínea b — último exercício social exigível

O patrimônio líquido médio é calculado por:

$$
PL_b = \frac{PL_{\mathrm{inicial}}+PL_{\mathrm{final}}}{2}
$$

O retorno sobre o patrimônio líquido, expresso em percentual, é:

$$
RSPL_b = \frac{LL}{PL_b}\times 100
$$

Seja $t_{a,m}$ a TJLP em percentual ao ano, registrada no mês $m$ do exercício $a$, na série 256 do SGS. A referência normativa é a média aritmética dessas taxas:

$$
TJLP_b = \frac{1}{12}\sum_{m=1}^{12} t_{a,m}
$$

O script considera atendida a alínea b quando $RSPL_b \geq TJLP_b$, com PL médio positivo e sem prejuízo. Nesse caso, encerra a análise, dispensando as alternativas c e d. Caso contrário, indica a avaliação alternativa pela alínea c.

### 3.2. Alínea c — cinco últimos exercícios exigíveis

Se a rentabilidade do último exercício for inferior à TJLP ou houver prejuízo, a norma permite avaliar os cinco últimos exercícios. Essa alternativa é facultativa. O código reaproveita `PL_FINAL` e `LUCRO_LIQUIDO` do último exercício e solicita o preenchimento de `HISTORICO` quando necessário.

Para o ano-base $a$, sejam $PL_i$ o patrimônio líquido de encerramento e $LL_i$ o resultado líquido do exercício $i$:

$$
\overline{PL}_c = \frac{1}{5}\sum_{i=a-4}^{a} PL_i
$$

$$
\overline{LL}_c = \frac{1}{5}\sum_{i=a-4}^{a} LL_i
$$

$$
RSPL_c = \frac{\overline{LL}_c}{\overline{PL}_c}\times 100
$$

A referência é a menor TJLP anualizada registrada durante os cinco exercícios:

$$
TJLP_c = \min_{\substack{a-4\leq i\leq a\\1\leq m\leq 12}} t_{i,m}
$$

O atendimento ocorre quando $RSPL_c \geq TJLP_c$, com PL médio positivo. Não se calcula a média dos cinco RSPL individuais. Também não se calcula a menor das cinco médias anuais de TJLP: a alínea c do Anexo II estabelece a menor taxa divulgada no período.

Se o histórico estiver incompleto, o script registra a alínea c como pendente e ainda avalia a alínea d com base na alínea b.

### 3.3. Alínea d — patrimônio líquido mínimo

Se o retorno apurado pela alínea b ou c for positivo, mas inferior à TJLP correspondente, verifica-se se a entidade possui patrimônio líquido de pelo menos R$ 200.000,00:

$$
0 < RSPL_x < TJLP_x,\qquad x\in\{b,c\}
$$

$$
PL_{\mathrm{final}}\geq 200\,000\ \mathrm{reais}
$$

| Situação | Resultado |
|---|---|
| RSPL igual ou superior à referência | Atendimento por b ou c, conforme o cálculo. |
| RSPL positivo e inferior à referência, com PL final ≥ R$ 200 mil | Atendimento numérico pela alínea d, sujeito à comprovação documental. |
| RSPL positivo e inferior à referência, com PL final < R$ 200 mil | Não atendimento pela alínea d. |
| RSPL nulo ou negativo | Alínea d não aplicável. |
| PL médio não positivo | RSPL não utilizado para conclusão automática. |

O script usa o PL final do balanço mais recente para a alínea d.

## 4. Fluxograma da análise

```mermaid
flowchart TD
    A[Dados do último exercício exigível] --> B[Alínea b: calcular RSPL e TJLP média]
    B --> C{RSPL ≥ TJLP e sem prejuízo?}
    C -- Sim --> OKB[Atende pela alínea b]
    C -- Não --> D[Indicar alínea c: cinco exercícios, facultativa]
    D --> E{Histórico completo?}
    E -- Sim --> F[Calcular RSPL dos cinco exercícios e menor TJLP]
    E -- Não --> P[Registrar alínea c pendente]
    F --> G{RSPL dos cinco exercícios ≥ menor TJLP?}
    G -- Sim --> H[Registrar atendimento pela alínea c]
    G -- Não --> I[Registrar atendimento por c não demonstrado]
    H --> J[Alínea d: avaliar b e c quando calculada]
    I --> J
    P --> J
    J --> K{Algum RSPL positivo e inferior à sua TJLP, com PL final ≥ R$ 200 mil?}
    K -- Sim --> L[Registrar atendimento pela alínea d]
    K -- Não --> M[Sem atendimento pela alínea d]
    L --> N{Atendeu por c ou d?}
    M --> N
    N -- Sim --> O[Atende por pelo menos uma alternativa]
    N -- Não --> Q{Dados pendentes ou RSPL indefinido?}
    Q -- Sim --> R[Inconclusivo: complementar análise]
    Q -- Não --> S[Não atende aos critérios numéricos avaliados]
    classDef success fill:#e6f4ea,stroke:#26834a,color:#153d25;
    classDef pending fill:#fff3d6,stroke:#a87816,color:#513800;
    classDef fail fill:#fce8e6,stroke:#b64740,color:#601c17;
    class OKB,O success;
    class R,P pending;
    class S fail;
```

O diagrama representa a lógica do código, incluindo a avaliação da alínea d diretamente com base na alínea b, mesmo sem o histórico da alínea c. Comparações com RSPL indefinido são consideradas sem atendimento automático.

## 5. TJLP: Banco Central versus Receita Federal

As duas fontes oficiais apresentam a mesma taxa em bases temporais diferentes:

- [Banco Central — SGS, série 256](https://www3.bcb.gov.br/sgspub/consultarvalores/consultarValoresSeries.do?method=consultarSeries&series=256): taxa expressa em percentual **ao ano** (% a.a.), registrada mensalmente.
- [Receita Federal — tabela de TJLP](https://www.gov.br/receitafederal/pt-br/assuntos/orientacao-tributaria/pagamentos-e-parcelamentos/taxa-de-juros-de-longo-prazo-tjlp): valores mensais proporcionais (% a.m.), apresentados com quatro casas decimais.

A TJLP é fixada trimestralmente. Cada taxa anualizada permanece vigente durante os três meses do respectivo trimestre. Na tabela da Receita Federal, a conversão proporcional é:

$$
TJLP_{\mathrm{mensal}}=\frac{TJLP_{\mathrm{anualizada}}}{12}
$$

Por exemplo, em janeiro de 2025:

$$
\frac{7{,}97\%}{12}=0{,}6641666\ldots\%\approx0{,}6642\%
$$

Portanto, a saída `01/2025: 7.9700% a.a.` do script é compatível com o valor de `0,6642%` da Receita Federal. A conversão é proporcional, e não a obtenção de uma taxa mensal efetiva por capitalização composta.

### 5.1. Exemplo de referência para a alínea b: 2025

| Período | Receita Federal (% a.m.) | BCB (% a.a.) |
|---|---:|---:|
| Janeiro a março | 0,6642% | 7,97% |
| Abril a junho | 0,7208% | 8,65% |
| Julho a setembro | 0,7467% | 8,96% |
| Outubro a dezembro | 0,7558% | 9,07% |

$$
TJLP_b=\frac{7{,}97+8{,}65+8{,}96+9{,}07}{4}=8{,}6625\%\ \mathrm{a.a.}
$$

A média das quatro taxas trimestrais coincide com a média dos doze registros mensais, pois cada taxa se repete três vezes. A norma determina a utilização da série 256 em base anualizada; não se deve utilizar diretamente os valores mensais da Receita Federal, somá-los ou capitalizá-los para substituir a média normativa. A conversão inversa dos valores arredondados da Receita também pode introduzir pequenas diferenças.

### 5.2. Exemplo de referência para a alínea c: 2021–2025

| Ano | Menor TJLP (% a.a.) |
|---|---:|
| 2021 | 4,39% |
| 2022 | 6,08% |
| 2023 | 6,55% |
| 2024 | 6,53% |
| 2025 | 7,97% |

A menor taxa de todo o período é **4,39% a.a.**, registrada no primeiro trimestre de 2021. As taxas dos exemplos são históricas; o programa consulta os dados correspondentes ao ano-base informado.

## 6. Exemplo de utilização

Considere os seguintes valores fictícios:

```python
ANO_BALANCO = 2025
PL_INICIAL = 250000.00
PL_FINAL = 260000.00
LUCRO_LIQUIDO = 15000.00
```

Os cálculos resultam em:

$$
PL_b=\frac{250000+260000}{2}=255000
$$

$$
RSPL_b=\frac{15000}{255000}\times100\approx5{,}882353\%
$$

Como $5{,}882353\% < 8{,}6625\%$, a alínea b não é atendida. O programa indica a possibilidade de preenchimento do histórico para a alínea c. Entretanto, a rentabilidade é positiva e o PL final de R$ 260.000,00 supera o mínimo de R$ 200.000,00, permitindo atendimento numérico pela alínea d com base em b, sujeito à comprovação documental.

Caso se deseje avaliar também a alínea c, um exemplo fictício de preenchimento é:

```python
HISTORICO = {
    ANO_BALANCO - 4: (210000.00, 12000.00),
    ANO_BALANCO - 3: (220000.00, 10000.00),
    ANO_BALANCO - 2: (235000.00, 15000.00),
    ANO_BALANCO - 1: (250000.00, 15000.00),
}
```

Com o exercício de 2025 reaproveitado automaticamente, o PL médio é R$ 235.000,00, o resultado líquido médio é R$ 13.400,00 e o RSPL é aproximadamente 5,702128%, superior à referência de 4,39% a.a.; nesse exemplo, também há atendimento por c.

## 7. Consulta automática e rastreabilidade

O código utiliza a API pública do SGS:

```text
https://api.bcb.gov.br/dados/serie/bcdata.sgs.256/dados
```

Exemplo de [consulta JSON para 2025](https://api.bcb.gov.br/dados/serie/bcdata.sgs.256/dados?formato=json&dataInicial=01%2F01%2F2025&dataFinal=31%2F12%2F2025).

A função `consultar_tjlp(inicio, fim)` monta o intervalo de consulta, verifica a existência de exatamente um registro por mês e imprime a URL e as taxas recuperadas. São esperados 12 registros na alínea b e 60 na alínea c. Falhas de conexão, registros duplicados ou séries incompletas interrompem a execução com mensagem de erro.

As funções auxiliares `D`, `media`, `rspl` e `avaliar_d` realizam a conversão para `Decimal`, a média aritmética, o cálculo do retorno e a verificação do PL mínimo. A comparação é realizada sem arredondamento prévio para as casas decimais exibidas; a divisão segue a precisão do contexto `Decimal` do Python.

## 8. Limitações e interpretação dos resultados

- A análise abrange exclusivamente os critérios numéricos das alíneas b, c e d do Anexo II, aplicável às AR. Não deve ser extrapolada para outras categorias de entidades.
- O item 3.2 também prevê a alternativa de parecer de contador com certificação CNAI. O script não avalia essa alternativa nem os demais requisitos do documento.
- Não é feita validação da autenticidade, exigibilidade ou consistência dos documentos contábeis.
- O tratamento de PL médio nulo ou negativo é uma salvaguarda do código: impede divisão por zero ou interpretação artificialmente positiva de prejuízo dividido por PL negativo. Esses casos exigem análise individualizada se não houver outra alternativa demonstrada.
- Se b e d não forem atendidas e faltarem os dados de c, a conclusão é inconclusiva, e não de não atendimento definitivo.
- A ferramenta pressupõe cinco exercícios consecutivos coincidentes com anos civis; situações diferentes exigem adaptação.
- Em caso de alteração normativa, é necessário revisar a metodologia e o limite de PL antes de utilizar o script.

## 9. Referências oficiais

1. [ITI — DOC-ICP-03, versão 7.2, Resolução CG ICP-Brasil nº 178, texto compilado](https://www.gov.br/iti/pt-br/assuntos/legislacao/documentos-principais/resolucao178_doc-icp-03_compilada.pdf), Anexo II, item 3.2, página impressa 42 (44ª página do arquivo PDF).
2. [Banco Central do Brasil — SGS, série 256: TJLP](https://www3.bcb.gov.br/sgspub/consultarvalores/consultarValoresSeries.do?method=consultarSeries&series=256).
3. [Receita Federal — Taxa de Juros de Longo Prazo (TJLP)](https://www.gov.br/receitafederal/pt-br/assuntos/orientacao-tributaria/pagamentos-e-parcelamentos/taxa-de-juros-de-longo-prazo-tjlp).
