# Dynamic Data Visualization Dashboard

A powerful web application for uploading, analyzing, and visualizing data from Excel (.xlsx, .xls) and CSV files.

## Features

- **Drag & Drop File Upload**: Easy file upload interface
- **Automatic Data Analysis**: 
  - Column type inference (numerical, categorical, datetime)
  - Summary statistics
  - Missing value detection
  - Data preview
- **Automatic Chart Generation**:
  - Bar charts for categorical distributions
  - Line graphs for time series
  - Pie charts for proportions
  - Box plots for statistical spread
  - Histograms for frequency distributions
  - Scatter plots for correlations
- **Interactive Dashboard**:
  - Column selection
  - Chart type selection
  - Customizable titles, labels, and colors
  - Real-time chart previews
- **Performance Optimized**: Handles large datasets efficiently

## Installation

1. Clone or download this repository

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the Flask server:
```bash
python app.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

3. Upload a data file (.xlsx, .xls, or .csv)

4. Explore the automatic analysis and create visualizations!

## Technology Stack

- **Backend**: Flask (Python)
- **Data Processing**: Pandas, NumPy
- **Visualization**: Matplotlib, Seaborn
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)

## File Structure

```
proj_dataVisu/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── utils/
│   ├── data_analyzer.py   # Data analysis logic
│   └── chart_generator.py # Chart generation logic
├── templates/
│   └── index.html         # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css     # Stylesheet
│   └── js/
│       └── app.js         # Frontend JavaScript
└── uploads/               # Uploaded files (created automatically)
```

## API Endpoints

- `GET /` - Main dashboard page
- `POST /upload` - Upload and analyze data file
- `POST /analyze` - Re-analyze uploaded data
- `POST /visualize` - Generate chart visualization
- `POST /preview` - Get data preview

## License

MIT License

