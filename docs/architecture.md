# Architecture

The raw volume supplies batch CSVs. Each stage materializes managed Delta tables in the selected catalog. The SQL reporting view reads the current Gold tables. Customer geography is available through a separate customer join.

```mermaid
flowchart LR
  A[Five reference feeds] --> B[Bronze Delta]
  F[Daily order lines] --> B
  B --> C[Silver cleaning and keys]
  C --> D[Gold dimensions]
  C --> E[Gold order lines]
  X[Fixed FX rates] --> E
  D --> V[SQL reporting view]
  E --> V
  V --> Q[Monthly and product analysis]
```

## Star schema
```mermaid
erDiagram
  GLD_DIM_DATE ||--o{ GLD_FACT_ORDER_ITEMS : date_id
  GLD_DIM_PRODUCTS ||--o{ GLD_FACT_ORDER_ITEMS : product_id
  GLD_DIM_CUSTOMERS ||--o{ GLD_FACT_ORDER_ITEMS : customer_id
  GLD_FACT_ORDER_ITEMS {
    string transaction_id PK
    int seq_no PK
    int date_id FK
    string customer_id FK
    string product_id FK
    bigint net_amount_inr
  }
```

These are intended logical keys. The pipeline does not enforce foreign keys.

## Validation
```mermaid
flowchart TD
  A[CSV audit] --> B[Review duplicate keys]
  B --> C[Silver parsing]
  C --> D{Timestamp and pricing complete?}
  D -->|No| E[Stop and inspect]
  D -->|Yes| F[Write Gold]
  F --> G[Run manual SQL checks]
  G --> H{Exceptions?}
  H -->|Yes| E
  H -->|No| I[Analyze sales]
```

[Pipeline SVG](../architecture/pipeline.svg) · [Model SVG](../architecture/model.svg) · [Quality SVG](../architecture/quality.svg)
