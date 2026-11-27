# stock-review-lite · Resumen diario de tu lista de seguimiento (versión ligera)

**Haz un fork, edita un solo archivo de lista y recibe un informe diario con datos de tus acciones tras cada cierre del mercado de EE. UU.: sin clave API, sin LLM y sin servidor.**

> ⚠️ **No es asesoramiento de inversión**
> Esta herramienta solo organiza datos públicos del mercado en tablas de hechos: sin calificaciones, sin pronósticos y sin sugerencias de compra o venta. Los datos proceden de una fuente pública gratuita y pueden sufrir retrasos o revisiones; contrasta siempre con los datos de tu bolsa o bróker.

[中文](README.md) · [English](README.en.md) · [Português](README.pt.md)

## Cómo es el informe

Un archivo por día de negociación en `reports/YYYY-MM-DD.md`. Resultado real del 2026-11-27 (sesión acortada, de ahí los volúmenes bajos):

| Symbol | Close | Day % | Vol vs 20D Avg | From 52W High | From 52W Low | vs MA20 | vs MA60 |
|---|---:|---:|---:|---:|---:|---:|---:|
| AAPL | 358.46 | +0.81% | 0.27× | -0.66% | +47.26% | +2.67% | +5.19% |
| MSFT | 491.10 | +0.24% | 0.23× | -12.17% | +40.64% | -4.68% | -4.78% |
| SPY | 725.71 | +1.26% | 0.39× | -7.15% | +15.32% | -1.69% | -4.27% |

Cada fila contiene solo hechos comprobables: cierre, variación del día, volumen frente a la media de los 20 días anteriores, distancia al máximo/mínimo de 52 semanas y desviación respecto a las medias MA20/MA60.

## Puesta en marcha en 5 minutos

1. **Haz un fork de este repositorio.**
2. **Edita `watchlist.txt`**: un símbolo de EE. UU. por línea (los ejemplos son AAPL / MSFT / SPY).
3. **Activa el flujo de trabajo**: en tu fork, abre la pestaña **Actions** y habilita «Daily watchlist review» (GitHub desactiva por defecto los flujos programados en los forks; es un solo clic, una única vez).
4. Listo. Se ejecuta los días laborables a las 21:30 UTC, tras el cierre de EE. UU., y guarda cada informe en `reports/`. También puedes lanzarlo a mano (workflow_dispatch).

Para probarlo en local:

```bash
python3 review.py   # solo biblioteca estándar de Python, nada que instalar
```

## Opcional: un Issue diario con el resumen

Desactivado por defecto. Añade la variable del repositorio `CREATE_SUMMARY_ISSUE` = `true` (Settings → Secrets and variables → Actions → Variables) y el flujo abrirá también un Issue con el informe del día.

## Diferencias frente a los informes diarios basados en LLM

- **Sin clave API y sin coste diario**: se ejecuta dentro de la cuota gratuita de GitHub Actions.
- **Hechos, no opiniones**: cada cifra se recalcula desde las velas diarias; ningún modelo genera texto.
- **Solo biblioteca estándar**: un único archivo Python, sin dependencias.

## Definición de las métricas

- **Day %**: cierre más reciente frente al cierre del día anterior.
- **Vol vs 20D Avg**: volumen más reciente ÷ volumen medio de los 20 días anteriores (sin contar el último día).
- **From 52W High / Low**: cierre frente al máximo más alto / mínimo más bajo de los últimos 252 días de negociación.
- **vs MA20 / MA60**: cierre frente a la media de cierres de los últimos 20 / 60 días (incluido el último día).
- Si un símbolo no tiene datos, muestra `data unavailable` y no interrumpe el resto del informe.
- La fecha del informe es el último día de negociación presente en los datos.

## Fuente de datos

Velas diarias del endpoint público de gráficos de Yahoo Finance (`query1.finance.yahoo.com/v8/finance/chart`), gratuito y sin clave. Los valores de fin de día pueden ser revisados ligeramente por la fuente.

## Licencia

MIT © 2026 Guangyi Zhao
