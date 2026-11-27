# stock-review-lite · Revisão diária da sua watchlist (versão leve)

**Faça um fork, edite um único arquivo de lista e receba um relatório diário factual das suas ações após cada fechamento do mercado dos EUA: sem chave de API, sem LLM e sem servidor.**

> ⚠️ **Não é recomendação de investimento**
> Esta ferramenta apenas organiza dados públicos de mercado em tabelas de fatos: sem classificações, sem previsões e sem sugestões de compra ou venda. Os dados vêm de uma fonte pública gratuita e podem ter atraso ou revisões; confira sempre com os dados da sua bolsa ou corretora.

[中文](README.md) · [English](README.en.md) · [Español](README.es.md)

## Como é o relatório

Um arquivo por dia de pregão em `reports/YYYY-MM-DD.md`. Resultado real de 2026-11-27 (sessão encurtada, daí os volumes baixos):

| Symbol | Close | Day % | Vol vs 20D Avg | From 52W High | From 52W Low | vs MA20 | vs MA60 |
|---|---:|---:|---:|---:|---:|---:|---:|
| AAPL | 358.46 | +0.81% | 0.27× | -0.66% | +47.26% | +2.67% | +5.19% |
| MSFT | 491.10 | +0.24% | 0.23× | -12.17% | +40.64% | -4.68% | -4.78% |
| SPY | 725.71 | +1.26% | 0.39× | -7.15% | +15.32% | -1.69% | -4.27% |

Cada linha traz apenas fatos verificáveis: fechamento, variação do dia, volume frente à média dos 20 pregões anteriores, distância da máxima/mínima de 52 semanas e desvio em relação às médias MA20/MA60.

## Configuração em 5 minutos

1. **Faça um fork deste repositório.**
2. **Edite `watchlist.txt`**: um código dos EUA por linha (os exemplos são AAPL / MSFT / SPY).
3. **Ative o workflow**: no seu fork, abra a aba **Actions** e habilite “Daily watchlist review” (o GitHub desativa por padrão os workflows agendados em forks; é um clique único).
4. Pronto. Ele roda nos dias úteis às 21:30 UTC, após o fechamento dos EUA, e salva cada relatório em `reports/`. Também pode ser acionado manualmente (workflow_dispatch).

Para testar localmente:

```bash
python3 review.py   # apenas a biblioteca padrão do Python, nada para instalar
```

## Opcional: um Issue diário com o resumo

Desativado por padrão. Adicione a variável do repositório `CREATE_SUMMARY_ISSUE` = `true` (Settings → Secrets and variables → Actions → Variables) e o workflow também abrirá um Issue com o relatório do dia.

## Diferenças em relação aos relatórios diários baseados em LLM

- **Sem chave de API e sem custo diário**: roda dentro da cota gratuita do GitHub Actions.
- **Fatos, não opiniões**: cada número é recalculado a partir das barras diárias; nenhum modelo gera texto.
- **Apenas biblioteca padrão**: um único arquivo Python, sem dependências.

## Definição das métricas

- **Day %**: fechamento mais recente frente ao fechamento do pregão anterior.
- **Vol vs 20D Avg**: volume mais recente ÷ volume médio dos 20 pregões anteriores (sem contar o último dia).
- **From 52W High / Low**: fechamento frente à maior máxima / menor mínima dos últimos 252 pregões.
- **vs MA20 / MA60**: fechamento frente à média dos fechamentos dos últimos 20 / 60 pregões (incluindo o último dia).
- Se um código não tiver dados, mostra `data unavailable` e não interrompe o restante do relatório.
- A data do relatório é o último pregão presente nos dados.

## Fonte de dados

Barras diárias do endpoint público de gráficos do Yahoo Finance (`query1.finance.yahoo.com/v8/finance/chart`), gratuito e sem chave. Os valores de fim de dia podem ser levemente revisados pela fonte.

## Licença

MIT © 2026 Guangyi Zhao
