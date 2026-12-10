<a id="top"></a>

<p align="center">
  <a href="#read-the-dial">
    <img src="./assets/hero-3d.svg" width="100%" alt="Prabhat Tiwari · 3D Rotating Forecast Gyroscope and Live Engineering Telemetry" />
  </a>
</p>

<p align="center">
  <a href="#read-the-dial"><kbd> ◎ Read the Experiment </kbd></a> 
  <a href="#systems"><kbd> ⌘ Systems & Proofs </kbd></a> 
  <a href="#telemetry"><kbd> ⚡ Live Telemetry & Stack </kbd></a> 
  <a href="https://quantababy.vercel.app/"><kbd> ↗ 3D Portfolio </kbd></a> 
  <a href="https://quantababy.vercel.app/resume.pdf"><kbd> ↓ Resume PDF </kbd></a>
</p>

---

### Prabhat Tiwari

I build **forecasting systems, low-latency backends, and developer security tools**.

A warehouse can ship zero parts while customers are still waiting. I built **Celeris** to expose the demand an empty shelf hides—and I apply the same bias toward measurable reality across quantitative models, LLM firewalls, and CI/CD tooling.

<sub>B.Tech CSE (AI) · Galgotias College of Engineering & Technology (Class of 2027) · Greater Noida, IN</sub>

---

<a id="read-the-dial"></a>

## ◎ VolatilityForge — An Interactive Out-of-Sample Experiment

Every radial tick in my forecast dial tracks one out-of-sample date from [**VolatilityForge**](https://github.com/quantababy/VolatilityForge), predicting five-day realized variance for SPY. A bias correction to the HAR-RV baseline lowered average forecast loss by **18.54%**.

<p align="center">
  <picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="./assets/forecast-dial/compact-dark.png">
    <source media="(max-width: 600px) and (prefers-color-scheme: light)" srcset="./assets/forecast-dial/compact-light.png">
    <source media="(prefers-color-scheme: dark)" srcset="./assets/forecast-dial/cover-dark.png">
    <img width="880" alt="Radial plot of 1,196 VolatilityForge forecast dates" src="./assets/forecast-dial/cover-light.png">
  </picture>
</p>

> **Hypothesis check:** If average loss dropped 18.54%, did the corrected model win on most dates?

<details>
<summary><strong>01 · Reveal the win rate across 1,196 dates</strong></summary>

<br>

**No — it won on 496 of 1,196 dates (41.5%).**

Each thick copper stroke marks a date where the correction had lower QLIKE loss; each fine stroke marks a date where the baseline won. Start at 12 o'clock on the inner ring, read clockwise, and step outward one ring every 52 dates.

→ [Inspect every forecast, date by date (`CSV`)](https://github.com/quantababy/VolatilityForge/blob/3a1ce3338630b485a5e5d87cea69a48bb19cf679/reports/har_rv_five_day_oos_smearing_experiment.csv)

</details>

<details>
<summary><strong>02 · See what actually moved the average</strong></summary>

<br>

Grouping dates by subsequent realized variance exposes the asymmetry. Mean QLIKE loss dropped **47.36%** in the most volatile third of markets, but rose **63.96%** in the quietest third. Because tail gains masked calm-regime drift, **I kept the correction experimental**.

| Realized Variance Regime | Baseline QLIKE | Corrected QLIKE | Delta |
| :--- | ---: | ---: | ---: |
| Lowest third (calm) | `0.303` | `0.496` | `+63.96%` |
| Middle third (normal) | `0.155` | `0.140` | `-9.68%` |
| Highest third (stress) | `0.914` | `0.481` | `-47.36%` |

→ [Inspect the regime breakdown (`CSV`)](https://github.com/quantababy/VolatilityForge/blob/3a1ce3338630b485a5e5d87cea69a48bb19cf679/reports/har_rv_five_day_oos_smearing_regime_analysis.csv)

</details>

<details>
<summary><strong>03 · How the validation pipeline prevents lookahead leakage</strong></summary>

<br>

A training observation becomes eligible **only after its entire five-day outcome window has resolved**, keeping EWMA, GARCH, GJR-GARCH, HAR-RV, and LightGBM strictly comparable across walk-forward splits.

</details>

<br>

<p align="center">
  <img src="./assets/surface-3d.svg" width="100%" alt="Animated 3D Realized Variance Surface Manifold" />
</p>

---

<a id="systems"></a>

## ⌘ Selected Systems & Verifiable Proofs

| System | Domain | Measured Signal | Primary Stack |
| :--- | :--- | :--- | :--- |
| [**Celeris**](https://github.com/quantababy/celeris) | Supply-Chain Forecasting | `58,219` forecasts · `1,431 ms → 4.14 ms` cache | `Python` `SQLite` `HTTP` |
| [**VolatilityForge**](https://github.com/quantababy/VolatilityForge) | Quantitative ML | `-18.54%` OOS QLIKE · `1,196` walk-forward dates | `Python` `GARCH` `HAR-RV` `LightGBM` |
| [**AEGIS**](https://github.com/quantababy/aegis) | LLM Security Gateway | `0.2–0.7 ms` prompt triage · `6` threat classes | `FastAPI` `SSE` `React` |
| [**BumpGuard**](https://github.com/quantababy/bumpguard) | Supply-Chain DevSecOps | Diff-first AST risk scoring on npm PRs | `Python` `AST` `GitHub Actions` |
| [**VeritasChain**](https://github.com/quantababy/veritaschain) | AI Provenance & GNN | `451` passing unit tests · on-chain proofs | `FastAPI` `PyTorch GNN` `FAISS` `Solidity` |

### Inspect Under the Hood

<details>
<summary><strong>Celeris</strong> · Cutting dashboard summary latency by 99.7% (<code>1,431.83 ms → 4.14 ms</code>)</summary>

<br>

Re-opening the planning dashboard repeatedly queried SQLite to recompute the same exception summary across 595 parts and 6 regions. Keying an in-memory cache to the planner's **workflow revision** deterministically invalidates stale summaries on every edit—cutting warm local HTTP latency from **1,431.83 ms to 4.14 ms**.

→ [Inspect the cache commit and invalidation tests](https://github.com/quantababy/celeris/commit/03d14d0696a80396d1b17ac5924a98c8504bbe90)

</details>

<details>
<summary><strong>AEGIS</strong> · Sub-millisecond prompt firewall (<code>0.2–0.7 ms</code>) with live SSE telemetry</summary>

<br>

Screens requests before they reach a local language model. **Defense Guard V2** layers Shannon entropy triage, Base64 decoding, vector cosine similarity, and DAG-based red-teaming across six threat classes, streaming every decision live to a React console over **Server-Sent Events (SSE)**.

→ [Explore the AEGIS repository](https://github.com/quantababy/aegis)

</details>

<details>
<summary><strong>BumpGuard</strong> · Diff-first AST architecture over noisy package-wide scanning</summary>

<br>

Pull requests only show an npm version bump. BumpGuard extracts both releases safely in memory, diffs their ASTs, and flags **newly introduced** risky behaviors with calibrated risk scores in GitHub Actions.

→ [Read Architecture Decision Record `001-diff-first-architecture.md`](https://github.com/quantababy/bumpguard/blob/HEAD/docs/decisions/001-diff-first-architecture.md)

</details>

<details>
<summary><strong>VeritasChain</strong> · RAG + PyTorch Geometric GNN + cryptographic evidence trails</summary>

<br>

Full-stack fact-checking platform (`Python`, `FastAPI`, `React`, `TypeScript`) combining Trie/heap claim deduplication, LangChain/FAISS retrieval, PageRank + **PyTorch Geometric GNN** source-trust scoring, and Solidity/IPFS provenance—verified by **451 passing unit tests**.

→ [Explore the VeritasChain repository](https://github.com/quantababy/veritaschain)

</details>

---

<a id="telemetry"></a>

## ⚡ Live Telemetry & Engineering Matrix

<details>
<summary><strong>Expand live problem-solving & GitHub activity</strong>  <sub>(LeetCode 1612 rating · GFG 164+ · Auto-synced)</sub></summary>

<br>

<p align="center">
  <a href="https://leetcode.com/u/prabhat_4884/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://leetcard.jacoblin.cool/prabhat_4884?theme=dark&font=JetBrains%20Mono&ext=contest">
      <img width="48%" alt="LeetCode Live Stats" src="https://leetcard.jacoblin.cool/prabhat_4884?theme=light&font=JetBrains%20Mono&ext=contest">
    </picture>
  </a>
  <a href="https://github.com/quantababy">
    <img src="https://github-readme-stats-fast.vercel.app/api?username=quantababy&show_icons=true&theme=transparent&hide_border=true&title_color=e08e6d&icon_color=a78bfa&text_color=94a3b8" width="46%" alt="GitHub Live Stats" />
  </a>
</p>

<p align="center">
  <a href="https://leetcode.com/u/prabhat_4884/">LeetCode Profile</a> ·
  <a href="https://www.geeksforgeeks.org/profile/quantababy?tab=activity">GeeksforGeeks (164+ solved)</a>
</p>

</details>

<details>
<summary><strong>Expand technical stack</strong>  <sub>(Languages · Systems · Applied ML · 3D/Graphics · Infra)</sub></summary>

<br>

| Layer | Technologies |
| :--- | :--- |
| **Languages** | `Python` `Java` `C / C++` `TypeScript` `JavaScript` `SQL` `Solidity` |
| **Backend & Systems** | `FastAPI` `Flask` `Node.js` `Express` `REST` `WebSockets` `SSE` `Nginx` |
| **AI / ML & Quant** | `PyTorch` `PyTorch Geometric (GNN)` `LightGBM` `Scikit-learn` `GARCH / HAR-RV` `LangChain` `FAISS` |
| **Frontend & 3D Graphics** | `React` `Next.js` `Redux` `WebGL / Three.js` `GLSL Shaders` `HTML5 Canvas` `Web Audio API` |
| **Data & Infra** | `Docker` `PostgreSQL` `SQLite` `MongoDB` `Redis` `IPFS` `Vercel` `Railway` `GitHub Actions` |

</details>

---

## Get in Touch

Open to **Software Engineering & Applied ML internships** and **2027 new-grad roles**.

<p>
  <a href="mailto:rajkantiwari1412@gmail.com"><kbd> Email </kbd></a> 
  <a href="https://www.linkedin.com/in/quantababy/"><kbd> LinkedIn </kbd></a> 
  <a href="https://quantababy.vercel.app/"><kbd> 3D Portfolio </kbd></a> 
  <a href="https://quantababy.vercel.app/resume.pdf"><kbd> Resume PDF </kbd></a> 
  <a href="https://leetcode.com/u/prabhat_4884/"><kbd> LeetCode </kbd></a> 
  <a href="#top"><kbd> ↑ Top </kbd></a>
</p>
