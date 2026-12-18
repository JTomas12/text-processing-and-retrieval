# PRI Project 2024

How do you find a species when you know its habitat or behavior but have no idea what it’s called? Our system searches species descriptions with Apache Solr. Our team compared keyword ranking, query-specific boosts and vector filtering across six search topics.

**FEUP · Information Retrieval · 2024**  
**Team credits** — Nuno França, Rodrigo Esteves, Joao Tomas Teixeira, Isabel Silva

We worked together on data collection, indexing, the React interface, semantic retrieval and evaluation. This portfolio edition adds fictional examples, a local search demo and an analysis of the team’s 30 archived evaluation reports.

## Try it locally

From the repository root, use Python 3.9+ with SQLite FTS5. On Windows, use `py` if `python` is unavailable.

```bash
python demo/search.py "invasive Portugal"
python evaluation/analyze.py
python test_project.py
```

The first command finds **Silver marsh reed**. The lightweight demo uses SQLite BM25 on eight fictional records. The other commands summarize the original experiments and check the sample queries and archived metrics.

## Run the React interface with Solr

For local development, install Docker Compose, Python and Node.js with npm. Start Docker, then run these commands from the repository root.

```bash
docker compose up -d
python demo/search.py --seed
cd frontend
npm ci --legacy-peer-deps
npm start
```

Open [PRI Project 2024](http://localhost:3000) and search for `nocturnal`. Expect three records. The development server proxies searches to the local Solr core `pri-project-2024` on port 8983. This demo uses Solr’s default dynamic text fields. Stop the interface with Ctrl+C, then run `docker compose down` from the repository root.

## What the team found

**The clearest gain came from tuning keyword search.** Across six topics, the tuned queries improved mean average precision from **0.7822 to 0.8278**. The first page changed less dramatically. Across 60 top-ten positions, the number of relevant results rose from 51 to 52.

## Where tuning helped

Average precision (AP) rewards systems that place relevant documents early throughout the ranking. Precision at ten (P@10) counts the fraction of the first ten hits judged relevant.

| Search topic | Baseline AP | Tuned AP | Change | Relevant hits in top 10 |
|---|---:|---:|---:|---:|
| Q2 · Largest animals | 0.8502 | 0.9113 | +0.0611 | 9 → 10 |
| Q3 · Lifespan of Atlantic aquatic species | 0.6375 | 0.6401 | +0.0026 | 8 → 7 |
| Q4 · Endangered species in Portugal | 0.7637 | 0.8347 | +0.0710 | 9 → 9 |
| Q5 · Venomous animals in Australia | 0.9840 | 0.9128 | −0.0712 | 10 → 10 |
| Q6 · Impact of invasive species | 0.7265 | 0.9006 | **+0.1741** | 7 → 9 |
| Q7 · Nocturnal behavior | 0.7310 | 0.7674 | +0.0364 | 8 → 7 |

For Q6 the tuned query gave extra weight to “invasive” in article introductions and sections. Two more relevant results appeared in the first ten. Several query parameters changed together, so this experiment cannot isolate the effect of any single boost.

Q5 shows why both metrics matter. The first ten results stayed fully relevant, even as the overall ranking got worse. For a reader browsing one page, that drop in AP would be easy to miss.

## How the team built the search system

```mermaid
flowchart TD
    W[Wikispecies and Wikipedia] --> P[Python extraction and normalization]
    P --> L[Solr text index]
    P --> S[300-document subset]
    S --> M[MiniLM embeddings]
    M --> V[Solr vector and text index]
    U[React and TypeScript interface] --> L
    L --> B[Baseline and boosted queries]
    V --> K[Nearest-neighbor filter and text ranking]
    B --> E[Offline evaluation with trec_eval]
    K --> E
```

- **Collection.** The ten enriched JSON files contain 328,223 distinct record keys. This measures the collected material. The final searchable index size was not recorded in the archive.
- **Keyword search.** Solr’s eDisMax parser lets the system weight matches in introductions, article sections and taxonomy fields differently. The team also tested phrase boosts and query-specific rules.
- **Vector experiments.** The team encoded introductions and sections with Sentence Transformers’ `all-MiniLM-L6-v2`. The experiment used 300 documents with 384-dimensional vectors and cosine similarity. Solr used nearest neighbors to filter candidates before keyword ranking.
- **Interface.** The React app sends text queries to Solr and displays matching records. The vector experiments ran separately.

## Did extra tuning help vector-filtered search?

| Configuration | Mean AP | Mean P@10 |
|---|---:|---:|
| Keyword baseline | 0.7822 | 0.8500 |
| Tuned keyword | 0.8278 | 0.8667 |
| Vector filter + keyword ranking | 0.8379 | 0.8833 |
| Vector filter + additional tuning | 0.8379 | 0.8833 |
| Frontend evaluation run | 0.6627 | 0.6333 |

The two vector-filtered runs tie at four decimal places. Additional tuning improved Q3 by 0.0643 AP but lost 0.1052 on Q5. A single average hides those trade-offs.

**Compare within each pair.** The baseline and tuned keyword runs share the same relevant document IDs for each topic. The two vector-filtered runs also match each other. The relevance sets differ across groups, and the frontend run returned only 30 documents per topic. These scores cannot establish whether vector search beats keyword search.

With only six topics and topic-specific tuning, the results describe these examples. A follow-up experiment should freeze the corpus and relevance judgments, tune on a separate set of topics, then measure P@10, MAP and latency on unseen queries.

## Reproduce the summary

Run from the repository root. No packages, credentials or network access are required.

```bash
python evaluation/analyze.py
```

[metrics.csv](evaluation/metrics.csv) contains one row per configuration and topic from the 30 archived milestone 3 reports. Each report evaluated one query, so its `map` value is that query’s AP. [analyze.py](evaluation/analyze.py) averages the six equally weighted scores and prints paired differences. Inputs were already rounded to four decimals.

This reproduces the summary from reported metrics. Rebuilding the index or independently scoring the original rankings requires the team’s source data and relevance judgments, which are outside this repository.

## Explore the original code

| Folder | Contents |
|---|---|
| [Data collection](research/milestone1) | Wikispecies and Wikipedia extraction, transformation notebooks with outputs cleared |
| [Keyword retrieval](research/milestone2) | Solr schema, example queries and evaluation utilities |
| [Ranking experiments](research/milestone3) | MiniLM encoding, search configurations, vector filters and raw metric reports |
| [Web interface](frontend) | Team React and TypeScript app adapted for the sample index |

The research folders preserve selected academic scripts with their original paths and assumptions. They require separate inputs, including the original corpus, relevance judgments, synonym lists and configured Solr cores. Some scripts fetch external data or overwrite files. Use the commands above for the self-contained examples.
