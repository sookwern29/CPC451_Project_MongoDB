# CPC451/CPC451W Big Data Technologies – MongoDB Project
## MongoDB Stand-alone vs Docker Container: E-Commerce Dataset Analysis

---

## Quick Start (5 commands)

```powershell
# 1. Install Python packages
pip install -r requirements.txt

# 2. Import dataset → Standalone MongoDB (must be running on port 27017)
python import_data.py --mode standalone

# 3. Start Docker container, then import dataset → Docker MongoDB (port 27018)
cd docker
docker-compose up -d
cd ..
python import_data.py --mode docker

# 4. Run all 4 analytical queries on both implementations
python run_queries.py --mode standalone
python run_queries.py --mode docker

# 5. Compare performance + generate report
python compare_performance.py
python generate_report.py
```

---

## Project Structure

```
CPC452 Project/
├── README.md                  ← This file
├── requirements.txt           ← Python dependencies
│
├── import_data.py             ← Imports CSV dataset into MongoDB
├── run_queries.py             ← Executes 4 analytical queries with timing
├── compare_performance.py     ← Side-by-side performance comparison
├── queries.js                 ← Mongosh versions of all 4 queries (for demo)
├── generate_report.py         ← Generates CPC451_Report.docx (Word document)
│
├── docker/
│   └── docker-compose.yml     ← MongoDB 7.0 Docker container config
│
├── results_standalone.json    ← Auto-generated after running standalone queries
└── results_docker.json        ← Auto-generated after running docker queries
```

---

## Prerequisites

### 1. MongoDB Community Server (Stand-alone)
1. Download **MongoDB 7.0 Community Server** from:  
   https://www.mongodb.com/try/download/community
2. Run the `.msi` installer → select **Complete** (includes MongoDB Compass)
3. Keep "Install MongoDB as a Service" checked ✓
4. Verify installation:
   ```
   mongod --version
   mongosh --version
   ```

### 2. Docker Desktop (Container implementation)
1. Download **Docker Desktop for Windows** from:  
   https://www.docker.com/products/docker-desktop/
2. Install with **WSL 2 backend** enabled
3. Start Docker Desktop (it must be running before using docker-compose)
4. Verify:
   ```
   docker --version
   docker-compose --version
   ```

### 3. Python 3.8+
```powershell
python --version          # Should be 3.8 or higher
pip install -r requirements.txt
```

---

## Dataset

| Property         | Value                                            |
|------------------|--------------------------------------------------|
| File             | ecommerce_dataset_+1m.csv                        |
| Location         | C:\Users\Sook Wern\Downloads\                   |
| Size             | 391.44 MB                                        |
| Records          | 1,000,123 rows                                   |
| Columns          | 63 attributes                                    |
| Topics covered   | Orders, Customers, Products, Payments, Shipping  |

---

## The 4 Analytical Queries

| # | Query Name                          | Business Insight                                      |
|---|-------------------------------------|-------------------------------------------------------|
| Q1 | Revenue Analysis by Country        | Top 10 markets by revenue & profit margin             |
| Q2 | Product Category Profitability     | Most/least profitable product categories              |
| Q3 | Customer Segment Purchase Behaviour | Order value & loyalty by customer segment            |
| Q4 | Payment Method Fraud Risk Analysis  | Fraud risk scores per payment channel                |

All 4 queries use MongoDB's **aggregation framework** (`$group`, `$sort`, `$addFields`, `$project`).  
They are **identical** across both implementations to ensure a fair performance comparison.

---

## Step-by-Step Workflow

### Step 1 – Stand-alone MongoDB

Make sure the MongoDB service is running:
```powershell
net start MongoDB
# OR open Services → MongoDB Server → Start
```

Import the dataset (takes ~3–8 minutes for 1M records):
```powershell
python import_data.py --mode standalone
```

Run the 4 queries:
```powershell
python run_queries.py --mode standalone
# Results saved to: results_standalone.json
```

Alternatively, run queries directly in mongosh:
```powershell
mongosh "mongodb://localhost:27017/ecommerce_db" queries.js
```

---

### Step 2 – Docker Container MongoDB

Start the container:
```powershell
cd docker
docker-compose up -d
# Check it's running:
docker ps
```

Import the dataset:
```powershell
cd ..
python import_data.py --mode docker
```

Run the 4 queries:
```powershell
python run_queries.py --mode docker
# Results saved to: results_docker.json
```

Run queries in mongosh (Docker):
```powershell
mongosh "mongodb://localhost:27018/ecommerce_db" queries.js
```

---

### Step 3 – Compare Performance

```powershell
python compare_performance.py
```

This reads both JSON result files and prints:
- Execution time for each query (standalone vs docker)
- Which implementation was faster per query
- Total combined execution time comparison

---

### Step 4 – Generate Report

```powershell
python generate_report.py
# Output: CPC451_Report.docx
```

The Word document includes:
- Pre-written Abstract, Introduction, Dataset Description
- Implementation steps for both standalone and Docker
- All 4 query pipelines with explanations
- Comparison tables (fill in your timing results)
- Lesson Learned template
- Conclusion and IEEE References
- Appendix A for group member contributions

**After generating:**
1. Fill in group member names
2. Replace `[FILL]` / `[PLACEHOLDER]` markers with actual results & screenshots
3. Apply 2-column layout: Word → Layout → Columns → Two

---

## Useful Commands Reference

```powershell
# Check MongoDB standalone status
mongosh "mongodb://localhost:27017" --eval "db.adminCommand('ping')"

# Check Docker MongoDB status  
mongosh "mongodb://localhost:27018" --eval "db.adminCommand('ping')"

# Count documents in collection
mongosh "mongodb://localhost:27017/ecommerce_db" --eval "db.orders.countDocuments()"

# Stop Docker container
cd docker && docker-compose down

# View Docker container logs
docker logs cpc451_mongodb
```

---

## Port Reference

| Implementation | Host Port | Container Port | Database    |
|----------------|-----------|----------------|-------------|
| Stand-alone    | 27017     | N/A (direct)   | ecommerce_db|
| Docker         | 27018     | 27017 (mapped) | ecommerce_db|

> Both ports can run simultaneously — they are completely independent instances.

---

## Submission Checklist

- [ ] `import_data.py` run successfully on both implementations (screenshots)  
- [ ] All 4 queries executed on standalone (screenshots of output)  
- [ ] All 4 queries executed on Docker (screenshots of output)  
- [ ] `compare_performance.py` output captured (table with timing)  
- [ ] `CPC451_Report.docx` completed with group member names, results, reflections  
- [ ] Presentation slides prepared (demo one query per implementation)  
- [ ] Recorded presentation (7–10 minutes) answering the 3 Q&A questions  
- [ ] IEEE references verified and formatted  
- [ ] Appendix A completed with individual contributions  
