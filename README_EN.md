# medinsure-nl-query-gateway

Natural Language Query Gateway for Medical Insurance Data: Hospital IT Department / Medical Insurance Office queries medical insurance settlement data via natural language, AI generates SQL, outputs structured reports and anomaly lists, while enforcing L1 read-only permissions and maintaining complete audit logs.

## Features

- **Natural Language Query**: NL → SQL conversion, supporting medical insurance settlement data queries
- **Inspection Mode**: Statistical anomaly + ICD code distribution anomaly detection
- **Data Lineage Tracing**: Field-level lineage chain from HIS → Billing System → Insurance Upload
- **Compliance Report Generation**: JSON/HTML reports for flight inspection evidence
- **L1/L2 Permission Classification**: Query read-only permission, inspection read-only annotation permission
- **Complete Audit Logs**: JSONL format, daily rotation

## Target Roles

- IT Department (primary)
- Medical Insurance Office (secondary)
- Medical Affairs Department (compliance evidence)

## Trigger Scenarios

- IT Department responds to temporary data extraction requests from medical insurance bureau
- Monthly settlement anomaly inspection
- Flight inspection data traceability

## Tech Stack

- Python 3.11 + FastAPI + Typer
- SQLGlot (SQL parsing and validation)
- OpenAI Compatible API (NL → SQL)
- pandas (data processing)

## Installation

```bash
# Clone and install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env and fill in OPENAI_API_KEY
```

## Configuration

Edit `config.yaml` to modify:

- `nl.confidence_threshold`: Confidence threshold (default 0.85)
- `audit.log_dir`: Audit log directory (default logs/)
- `anomaly.zscore_threshold`: Z-score anomaly threshold (default 3.0)
- `schema.field_aliases`: Field alias dictionary

## Usage

### CLI Mode

```bash
# Query mode
python -m src.cli.commands query --nl "最近一周内科门急诊结算TOP10科室" --output json

# Inspection mode
python -m src.cli.commands inspect --start-date 2026-01-01 --end-date 2026-01-31 --output html
```

### API Mode

```bash
# Start service
uvicorn src.main:app --host 0.0.0.0 --port 8000

# Health check
curl http://localhost:8000/health

# Query interface
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"nl_query": "最近一个月骨科手术结算"}'

# Inspection interface
curl "http://localhost:8000/inspect?start_date=2026-01-01&end_date=2026-01-31"

# Audit log query
curl "http://localhost:8000/audit?start_date=2026-05-01"

# Data lineage tracing
curl "http://localhost:8000/lineage/<billing_id>"

# Compliance report
curl "http://localhost:8000/report/compliance?billing_id=<sample>&format=html"
```

## API Documentation

Visit http://localhost:8000/docs for interactive API documentation.

## Deployment

### Docker Deployment

```bash
docker-compose up -d
```

### Environment Variables Configuration

Copy `.env.example` to `.env` and fill in `OPENAI_API_KEY` and other configurations.

### Validation

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"nl_query":"最近一周内科结算"}'
```

Stop service:

```bash
docker-compose down
```

## Testing

```bash
pytest tests/ -v
```

## Project Structure

```
medinsure-nl-query-gateway/
├── src/
│   ├── nl/          # Natural language parsing and SQL generation
│   ├── data/        # Data access adapter layer
│   ├── engine/      # Anomaly detection engine
│   ├── audit/       # Audit logs and report generation
│   ├── api/         # FastAPI routes
│   ├── cli/         # Typer CLI entry point
│   ├── main.py      # FastAPI main entry
│   └── config.py    # Configuration loading
├── tests/           # Unit tests
├── data/sample/     # Desensitized sample data
├── config.yaml      # Configuration file
├── requirements.txt # Dependency list
├── Dockerfile
└── docker-compose.yml
```

## License

MIT License

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
