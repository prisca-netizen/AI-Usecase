# IDAMP - Intent-Driven Agentic Medallion Pipeline

A full-stack data orchestration system where autonomous AI agents transform raw data through **Bronze → Silver → Gold layers** with **human approvals at critical checkpoints**.

## 🎯 What It Does

1. **Upload** raw CSV files via Streamlit UI
2. **Profile** data and suggest transformation rules (STTM)
3. **Human Review** & approval at 3 checkpoints (Bronze/Silver/Gold)
4. **Autonomous Execution** of transformations
5. **Report Generation** answering the business intent

## 🏗️ Architecture

### Medallion Layers

- **Bronze**: Raw ingestion (CSV → Parquet, metadata injection, no null handling)
- **Silver**: Cleansing (nulls handled, dedup, type casting, date standardization, surrogate key)
- **Gold**: Analytics-ready (joins, aggregations, intent-driven materialisation)

### Agent Types (Autonomous ReAct Agents)

- **Supervisor**: Orchestrates all phases, plans specialist dispatch
- **Profiler**: Inspects raw CSV files, outputs data profile JSON
- **STTM Generator**: Generates Source-to-Target Mapping rules for each layer
- **Bronze Agent**: Executes Bronze layer ingestion
- **Silver Agent**: Executes Silver layer cleansing
- **Gold Agent**: Executes Gold layer materialisation
- **Reporter**: Queries Gold tables, produces HTML executive report

### Phase Structure

| Phase | Description | HITL Gate |
|-------|-------------|-----------|
| **Phase 1** | Profile & Bronze STTM | ✅ Approve Bronze rules |
| **Phase 2** | Bronze Execute & Silver STTM | ✅ Approve Silver rules |
| **Phase 3** | Silver Execute & Gold STTM | ✅ Approve Gold rules |
| **Phase 4** | Gold Execute & Report | ✗ No gate |

## 📁 Folder Structure

```
Pris_testing/
├── idamp/                    # Core agent modules
│   ├── __init__.py
│   ├── constants.py          # System constants
│   ├── utils.py              # Utility functions
│   ├── profiler.py           # Profiler agent
│   ├── sttm.py               # STTM generator
│   ├── agents.py             # Bronze/Silver/Gold agents
│   ├── reporter.py           # Reporter agent
│   └── supervisor.py         # Orchestrator
├── data/
│   ├── bronze/               # Raw ingestion layer
│   ├── silver/               # Cleansed data layer
│   └── gold/                 # Analytics-ready layer
├── logs/                     # Execution logs
├── inputs/                   # Uploaded CSV files
├── outputs/                  # Phase outputs (profiles, STTM CSVs, reports)
├── app.py                    # Streamlit UI
├── sample.py                 # Hello world example
├── requirements.txt          # Dependencies
└── README.md                 # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip

### Installation

1. **Create and activate a virtual environment** (recommended):

```bash
python -m venv .venv
```

**Windows:**
```bash
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

2. **Install dependencies**:

```bash
pip install -r requirements.txt
```

3. **Run the Streamlit app**:

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📊 Usage

1. **Upload CSVs**: Use the file uploader in Phase 0
2. **Enter Intent**: Describe your business question in plain English (e.g., "What is the total sales by region?")
3. **Review & Approve**: 
   - Phase 1: Review data profiles and Bronze STTM → Approve
   - Phase 2: Review Bronze outputs and Silver STTM → Approve
   - Phase 3: Review Silver outputs and Gold STTM → Approve
   - Phase 4: Execute Gold and view final report
4. **Download Report**: Export the HTML executive report

## 📝 Example Business Intents

- "What is total revenue by product category?"
- "Show me the top 10 customers by purchase volume"
- "Aggregate daily sales by region and quarter"
- "Find duplicates in customer data"

## 🛠️ Testing

Test the hello world example:

```bash
python sample.py
```

Expected output:
```
Hello, world!
```

## 📂 Output Files

### After Each Phase:

- **Phase 1**: `outputs/profile_*.json`, `outputs/sttm_bronze.csv`
- **Phase 2**: `data/bronze/*.parquet`, `outputs/sttm_silver.csv`
- **Phase 3**: `data/silver/*.parquet`, `outputs/sttm_gold.csv`
- **Phase 4**: `data/gold/*.parquet`, `outputs/report.html`

### Logs:

- `logs/idamp_*.log` - Detailed execution logs

## 🔧 Configuration

Edit `idamp/constants.py` to customize:

- Layer paths (BRONZE_PATH, SILVER_PATH, GOLD_PATH)
- STTM actions and types
- Phase names

## 📚 Key Files

| File | Purpose |
|------|---------|
| `app.py` | Streamlit UI with 4-phase pipeline |
| `idamp/supervisor.py` | Phase orchestration & HITL gates |
| `idamp/profiler.py` | Data profiling agent |
| `idamp/sttm.py` | STTM generation agent |
| `idamp/agents.py` | Bronze/Silver/Gold execution agents |
| `idamp/reporter.py` | HTML report generation |

## 🎓 Architecture Notes

- **Autonomous Agents**: Each agent is self-contained and can operate independently
- **HITL Checkpoints**: Human approval required at Bronze/Silver/Gold STTM stages
- **Extensible Design**: Easy to add custom transformations in `idamp/agents.py`
- **Logging**: Full audit trail in `logs/` directory

## 🐛 Troubleshooting

**Issue**: "No module named 'streamlit'"
- **Solution**: Run `pip install -r requirements.txt`

**Issue**: "pandas could not be resolved"
- **Solution**: Ensure virtual environment is activated and dependencies installed

**Issue**: Permission denied on data folders
- **Solution**: The app auto-creates folders with proper permissions

## 📄 License

This is a demo/educational project.

## 👥 Support

For issues or questions, check the execution logs in `logs/` directory.

---

**IDAMP v0.1.0** - Intent-Driven Agentic Medallion Pipeline
