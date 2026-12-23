# career-coaster

Data and two small interactive charts for a post about AI scores, job forecasts and how well we read long trends.

- **Drag the AI line** (`demo/jobs.html`): set how much of a job AI handles and how much more of the work the world would buy if it were cheap. A two-line model gives back the headcount.
- **Draw it yourself** (`demo/draw.html`): draw four world trends from memory, see the real data, then draw 2075.

## What's here

| Path | What it is |
|---|---|
| `data/jobs.json` | 64 jobs: Microsoft AI applicability score and BLS projected change, 2025 to 2035 |
| `data/all_jobs.csv` | All 784 occupations with both a score and a forecast, joined by SOC code |
| `data/compare_all.py` | Builds that file from the BLS spreadsheet and prints the correlations |
| `data/ms_scores.csv` | Microsoft's full score list, copied from their repo |
| `data/owid.json` | Life expectancy (with the UN projection to 2075), extreme poverty, working hours, life satisfaction |
| `demo/build.py` | Injects the data into the two pages and writes `demo/dist/` |
| `images/` | The post's cover and chart |

```bash
python3 demo/build.py
```

Live: [drag the AI line](https://codepen.io/deavgprime/pen/ZYKdKqj) and [draw it yourself](https://codepen.io/deavgprime/pen/WbjqjaZ) on CodePen.

Then open `demo/dist/jobs.html` or `demo/dist/draw.html`. No dependencies, no network calls.

## The model

```js
const p = (1 - c) / (1 - c0);                       // human effort per unit of work, 1 = today
const humans = 100 * S * p / (1 + (S - 1) * p * p); // 100 = today's headcount
```

`c` is the share of the job AI handles, `c0` that share today, `S` how many times more of the work the world would buy if it were nearly free. The square on `p` is an assumption: with a plain `p` the headcount never rises. It is a toy: no wages, no new occupations, no cost of running the AI.

## Sources

- AI applicability scores: [microsoft/working-with-ai](https://github.com/microsoft/working-with-ai). The score is not a measure of whether AI can replace a job.
- Employment projections: [BLS Table 1.2, 2025 to 2035](https://www.bls.gov/emp/tables/emp-by-detailed-occupation.htm).
- Long-run series: [Our World in Data](https://ourworldindata.org) (UN World Population Prospects 2024, World Bank Poverty and Inequality Platform, Penn World Table, World Happiness Report), CC BY.

The 64 jobs in the demo are hand-picked, and their correlation between score and forecast (-0.27) does not hold up: across all 784 matched occupations it is 0.01, or -0.25 weighted by employment.
