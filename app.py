from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
import pandas as pd
import numpy as np
from utils.data_analyzer import DataAnalyzer
from utils.chart_generator import ChartGenerator
import io
import base64

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'xlsx', 'xls', 'csv'}

# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def convert_to_native_type(value):
    """Convert numpy/pandas types to native Python types for JSON serialization"""
    if pd.isna(value):
        return None
    if isinstance(value, (np.integer, np.int64, np.int32)):
        return int(value)
    if isinstance(value, (np.floating, np.float64, np.float32)):
        return float(value)
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    if isinstance(value, (pd.Timestamp,)):
        return str(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    return value

def convert_dict_to_native_types(data):
    """Recursively convert dictionary values to native Python types"""
    if isinstance(data, dict):
        return {key: convert_dict_to_native_types(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [convert_dict_to_native_types(item) for item in data]
    else:
        return convert_to_native_type(data)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Read the file
            if filename.endswith('.csv'):
                df = pd.read_csv(filepath)
            else:
                df = pd.read_excel(filepath)
            
            # Analyze the data
            analyzer = DataAnalyzer(df)
            analysis = analyzer.analyze()
            
            # Store dataframe info in session (simplified - in production use proper session management)
            # For now, we'll return the analysis and let frontend request visualizations
            
            return jsonify({
                'success': True,
                'filename': filename,
                'analysis': analysis
            })
        except Exception as e:
            return jsonify({'error': f'Error processing file: {str(e)}'}), 500
    else:
        return jsonify({'error': 'Invalid file type. Please upload .xlsx, .xls, or .csv files'}), 400

@app.route('/analyze', methods=['POST'])
def analyze_data():
    data = request.json
    filename = data.get('filename')
    
    if not filename:
        return jsonify({'error': 'Filename not provided'}), 400
    
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404
    
    try:
        # Read the file
        if filename.endswith('.csv'):
            df = pd.read_csv(filepath)
        else:
            df = pd.read_excel(filepath)
        
        # Analyze the data
        analyzer = DataAnalyzer(df)
        analysis = analyzer.analyze()
        
        return jsonify({
            'success': True,
            'analysis': analysis
        })
    except Exception as e:
        return jsonify({'error': f'Error analyzing data: {str(e)}'}), 500

@app.route('/visualize', methods=['POST'])
def visualize():
    data = request.json
    filename = data.get('filename')
    columns = data.get('columns', [])
    chart_type = data.get('chart_type', 'auto')
    options = data.get('options', {})
    
    if not filename:
        return jsonify({'error': 'Filename not provided'}), 400
    
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404
    
    try:
        # Read the file
        if filename.endswith('.csv'):
            df = pd.read_csv(filepath)
        else:
            df = pd.read_excel(filepath)
        
        # Generate chart
        chart_gen = ChartGenerator(df)
        chart_data = chart_gen.generate_chart(
            columns=columns,
            chart_type=chart_type,
            options=options
        )
        
        return jsonify({
            'success': True,
            'chart': chart_data
        })
    except Exception as e:
        return jsonify({'error': f'Error generating visualization: {str(e)}'}), 500

@app.route('/preview', methods=['POST'])
def preview_data():
    data = request.json
    filename = data.get('filename')
    rows = data.get('rows', 10)
    
    if not filename:
        return jsonify({'error': 'Filename not provided'}), 400
    
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404
    
    try:
        # Read the file (optimized for large files)
        if filename.endswith('.csv'):
            # For large CSV files, read only first chunk for preview
            df = pd.read_csv(filepath, nrows=min(rows * 2, 1000))
        else:
            # For Excel, read full file but limit preview display
            df = pd.read_excel(filepath)
            df = df.head(min(rows * 2, 1000))
        
        # Get total row count efficiently for large files
        try:
            if filename.endswith('.csv'):
                # Count lines in CSV file (more efficient than loading entire file)
                with open(filepath, 'r', encoding='utf-8') as f:
                    total_rows = sum(1 for _ in f) - 1  # Subtract header
            else:
                # For Excel, we need to load to count (but limit to reasonable size)
                full_df = pd.read_excel(filepath)
                total_rows = len(full_df)
        except:
            total_rows = len(df)
        
        # Return preview - convert to native types for JSON serialization
        preview = df.head(rows).to_dict('records')
        preview = convert_dict_to_native_types(preview)
        columns = list(df.columns)
        
        return jsonify({
            'success': True,
            'preview': preview,
            'columns': columns,
            'total_rows': int(total_rows)
        })
    except Exception as e:
        return jsonify({'error': f'Error reading file: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)

