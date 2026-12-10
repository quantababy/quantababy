<h1>
  <a href="#read-the-cover">
    <picture>
      <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./assets/forecast-dial/compact-dark.png">
      <source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./assets/forecast-dial/compact-light.png">
      <source media="(prefers-color-scheme: dark)" srcset="./assets/forecast-dial/cover-dark.png">
      <img width="1080" alt="Prabhat Tiwari · Backend systems and applied ML. Explore the dial made from 1,196 VolatilityForge forecast dates." src="./assets/forecast-dial/cover-light.png">
    </picture>
  </a>
</h1>

I’m **Prabhat Tiwari**. I build forecasting systems and developer tools. A warehouse can ship zero parts while customers are still waiting. I built Celeris to help planners see the demand an empty shelf can hide.

I study computer science and AI at Galgotias College of Engineering and Technology and graduate in 2027.

[Explore the projects](#selected-builds) · [Read the cover](#read-the-cover) · [Visit my portfolio](https://quantababy.vercel.app/)

## Read the cover

Each mark is one date in my experiment forecasting five-day variance for SPY, an S&P 500 ETF. A correction to the HAR-RV baseline lowered average forecast loss by **18.54%**. Did it also win on most dates?

<details>
<summary><strong>Count the winning dates</strong></summary>

**496 of 1,196 dates (41.5%).** Each thick copper stroke is a date when the correction had lower QLIKE loss. Each fine stroke is a date when the baseline won. Start at twelve o’clock on the inner ring, read clockwise, and move out one ring every 52 dates.

[Inspect the forecasts, date by date](https://github.com/quantababy/VolatilityForge/blob/3a1ce3338630b485a5e5d87cea69a48bb19cf679/reports/har_rv_five_day_oos_smearing_experiment.csv)

</details>

<details>
<summary><strong>Find what moved the average</strong></summary>

I grouped the dates by the variance that followed. Mean QLIKE loss fell **47.36%** in the most volatile third and rose **63.96%** in the quietest third. I kept the correction experimental.

| Realized variance | Baseline loss | Corrected loss |
| --- | ---: | ---: |
| Lowest third | 0.303 | 0.496 |
| Middle third | 0.155 | 0.140 |
| Highest third | 0.914 | 0.481 |

[Inspect the results by volatility group](https://github.com/quantababy/VolatilityForge/blob/3a1ce3338630b485a5e5d87cea69a48bb19cf679/reports/har_rv_five_day_oos_smearing_regime_analysis.csv)

</details>

## Selected builds

| Project | What you can inspect |
| --- | --- |
| [Celeris](https://github.com/quantababy/celeris) | A planning dashboard that accounts for demand hidden by stockouts. One hackathon prototype run produced **58,219 forecasts** across 595 parts and six regions. |
| [BumpGuard](https://github.com/quantababy/bumpguard) | A pull request shows which npm version changed. BumpGuard compares the two releases and shows reviewers which behaviors the update introduced. [Design decision](https://github.com/quantababy/bumpguard/blob/HEAD/docs/decisions/001-diff-first-architecture.md) |
| [VolatilityForge](https://github.com/quantababy/VolatilityForge) | I compare GARCH, HAR-RV, and LightGBM on one- and five-day forecasts. A training example becomes eligible only when its entire outcome is known. |
| [AEGIS](https://github.com/quantababy/aegis) | A FastAPI firewall screens requests before they reach a local language model. Server-sent events carry its decisions to a React console. |
| [VeritasChain](https://github.com/quantababy/veritaschain) | A fact-checker that ranks sources with PageRank and keeps the evidence behind each verdict available for inspection. |

<details>
<summary><strong>Inside Celeris · How I sped up the exception summary</strong></summary>

Opening the dashboard repeatedly meant asking SQLite for the same summary. I cached it by workflow revision so a planner’s edit would invalidate the old answer. In a warm, sequential local HTTP benchmark, mean latency on the summary endpoint fell from **1,431.83 ms to 4.14 ms**.

[Inspect the cache change and its invalidation tests](https://github.com/quantababy/celeris/commit/03d14d0696a80396d1b17ac5924a98c8504bbe90)

</details>

## Get in touch

I’m looking for software engineering and applied ML internships and 2027 graduate roles.

[Email me](mailto:rajkantiwari1412@gmail.com) · [LinkedIn](https://www.linkedin.com/in/quantababy/) · [LeetCode](https://leetcode.com/u/prabhat_4884/)
