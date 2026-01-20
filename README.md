# UIDAI Aadhaar Enrolment Data Analysis Dashboard

A comprehensive Streamlit-based dashboard for analyzing Aadhaar enrolment data across different demographic and geographic dimensions.

## Features

- **Descriptive Analysis**: Summary statistics by age group, state, and time period
- **Trend Analysis**: Time-series visualizations showing enrolment patterns over time
- **Regional Comparison**: State and district-wise enrolment comparisons
- **Demographic Analysis**: Age group-wise breakdown and insights
- **Interactive Visualizations**: Dynamic charts using Plotly
- **Data Insights**: Automated key findings and conclusions

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:

**Option 1 - Using Python module (Recommended):**
```bash
python -m streamlit run app.py
```

**Option 2 - Using run scripts:**
- Windows (PowerShell): `.\run.ps1`
- Windows (CMD): `run.bat`
- Linux/Mac: `streamlit run app.py`

The application will open automatically in your default web browser at `http://localhost:8501`

## Neon Postgres (Optional)

To persist uploaded CSVs into Neon Postgres:

1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`
2. Set:
   - `DATABASE_URL="postgresql://..."`

The app will automatically create tables (`aadhaar_uploads`, `aadhaar_enrolments`) and insert uploaded rows as JSONB.

## Usage

1. Upload your Aadhaar Enrolment CSV file using the file uploader
2. Navigate through different analysis sections using the sidebar
3. Use interactive filters to explore specific regions or time periods
4. View insights and conclusions in the dedicated section

## Data Format

The CSV file should contain the following columns:
- Date/Enrolment Date
- State
- District
- PIN Code (optional)
- Age categories (0-5 years, 5-17 years, 18+ years)
- Enrolment counts

## Project Structure

```
.
├── app.py                      # Main Streamlit application
├── utils.py                    # Data processing utilities
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
├── QUICK_START.md             # Quick start guide
├── SAMPLE_DATA_STRUCTURE.md   # Data format guide
└── .gitignore                 # Git ignore file
```

## Quick Start

1. Install dependencies: `pip install -r requirements.txt`
2. Run the app: `streamlit run app.py`
3. Upload your CSV file using the sidebar
4. Explore the different analysis sections

For detailed instructions, see `QUICK_START.md`

## Features in Detail

### 📈 Overview Dashboard
- Total records count
- Geographic coverage (states, districts)
- Data quality metrics
- Column information and statistics
- Data preview table

### 📅 Trend Analysis
- Overall enrolment trends over time
- Monthly/yearly aggregations
- State-wise trend comparisons
- Interactive time period selection

### 🗺️ Regional Analysis
- Top N states by enrolment
- District-wise comparisons
- State-filtered district analysis
- PIN code distribution (if available)

### 👥 Demographic Analysis
- Age group distribution (pie charts)
- State-wise age group comparisons
- Age group statistics table
- Interactive state selection

### 💡 Insights & Conclusions
- Automated key findings
- Data quality metrics
- Top performing regions
- Growth trend analysis
