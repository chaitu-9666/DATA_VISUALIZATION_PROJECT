import pandas as pd
import numpy as np
from datetime import datetime

class DataAnalyzer:
    def __init__(self, df):
        self.df = df.copy()
    
    def convert_to_native_type(self, value):
        """Convert numpy/pandas types to native Python types for JSON serialization"""
        if pd.isna(value):
            return None
        if isinstance(value, (np.integer, np.int64, np.int32)):
            return int(value)
        if isinstance(value, (np.floating, np.float64, np.float32)):
            return float(value)
        if isinstance(value, (np.bool_, bool)):
            return bool(value)
        if isinstance(value, (pd.Timestamp, datetime)):
            return str(value)
        if isinstance(value, np.ndarray):
            return value.tolist()
        return value
    
    def infer_column_type(self, col):
        """Infer the type of a column"""
        if col in self.df.columns:
            series = self.df[col]
            
            # First check for numeric (before datetime to avoid misclassification)
            if pd.api.types.is_numeric_dtype(series):
                return 'numerical'
            
            # Check for datetime (only for non-numeric columns)
            if pd.api.types.is_datetime64_any_dtype(series):
                return 'datetime'
            
            # Try to convert to datetime (only for object/string types)
            # Skip if it's clearly numeric
            if pd.api.types.is_object_dtype(series):
                try:
                    # Only try datetime conversion for object types
                    # and verify it's actually a datetime (not just numbers that can be parsed)
                    test_series = series.dropna().head(100)
                    if len(test_series) > 0:
                        parsed = pd.to_datetime(test_series, errors='coerce')
                        # Only classify as datetime if most values were successfully parsed
                        if parsed.notna().sum() / len(test_series) > 0.8:
                            # Double-check: if the parsed dates are all the same or very similar to original,
                            # it's likely a datetime
                            return 'datetime'
                except:
                    pass
            
            # Check for categorical (low cardinality)
            unique_ratio = series.nunique() / len(series) if len(series) > 0 else 0
            if unique_ratio < 0.1 and series.nunique() < 50:
                return 'categorical'
            
            # Default to categorical for string types
            if pd.api.types.is_object_dtype(series):
                return 'categorical'
            
            return 'other'
    
    def get_summary_stats(self, col):
        """Get summary statistics for a column"""
        if col not in self.df.columns:
            return None
        
        series = self.df[col]
        missing_count = series.isna().sum()
        stats = {
            'count': int(len(series)),
            'missing': self.convert_to_native_type(missing_count),
            'missing_percent': self.convert_to_native_type((missing_count / len(series) * 100) if len(series) > 0 else 0)
        }
        
        col_type = self.infer_column_type(col)
        stats['type'] = col_type
        
        if col_type == 'numerical':
            stats.update({
                'mean': self.convert_to_native_type(series.mean()) if not series.empty else None,
                'median': self.convert_to_native_type(series.median()) if not series.empty else None,
                'std': self.convert_to_native_type(series.std()) if not series.empty else None,
                'min': self.convert_to_native_type(series.min()) if not series.empty else None,
                'max': self.convert_to_native_type(series.max()) if not series.empty else None,
                'q25': self.convert_to_native_type(series.quantile(0.25)) if not series.empty else None,
                'q75': self.convert_to_native_type(series.quantile(0.75)) if not series.empty else None
            })
        elif col_type == 'categorical':
            value_counts = series.value_counts()
            # Convert value_counts dict to native types
            top_values = {}
            for key, val in value_counts.head(10).items():
                native_key = self.convert_to_native_type(key)
                native_val = self.convert_to_native_type(val)
                top_values[native_key] = native_val
            
            stats.update({
                'unique': self.convert_to_native_type(series.nunique()),
                'top_values': top_values
            })
        elif col_type == 'datetime':
            stats.update({
                'min_date': str(series.min()) if not series.empty else None,
                'max_date': str(series.max()) if not series.empty else None
            })
        
        return stats
    
    def suggest_chart_type(self, columns):
        """Suggest appropriate chart type based on column types"""
        if not columns:
            return 'bar'
        
        types = [self.infer_column_type(col) for col in columns]
        
        # Time series
        if 'datetime' in types and 'numerical' in types:
            return 'line'
        
        # Correlation/scatter
        if len(columns) >= 2 and all(t == 'numerical' for t in types):
            return 'scatter'
        
        # Categorical distribution
        if len(columns) == 1 and types[0] == 'categorical':
            return 'bar'
        
        # Numerical distribution
        if len(columns) == 1 and types[0] == 'numerical':
            return 'histogram'
        
        # Multiple numerical - box plot
        if len(columns) >= 1 and all(t == 'numerical' for t in types):
            return 'box'
        
        # Default
        return 'bar'
    
    def analyze(self):
        """Perform comprehensive data analysis"""
        analysis = {
            'shape': {
                'rows': len(self.df),
                'columns': len(self.df.columns)
            },
            'columns': {},
            'missing_data': {},
            'data_types': {},
            'summary': {}
        }
        
        # Analyze each column
        for col in self.df.columns:
            col_type = self.infer_column_type(col)
            stats = self.get_summary_stats(col)
            
            analysis['columns'][col] = {
                'type': col_type,
                'stats': stats
            }
            analysis['data_types'][col] = col_type
            analysis['missing_data'][col] = {
                'count': stats['missing'],
                'percent': stats['missing_percent']
            }
        
        # Overall summary
        total_missing = self.df.isna().sum().sum()
        total_cells = len(self.df) * len(self.df.columns)
        analysis['summary'] = {
            'total_missing': self.convert_to_native_type(total_missing),
            'total_cells': int(total_cells),
            'missing_percent': self.convert_to_native_type((total_missing / total_cells * 100) if total_cells > 0 else 0),
            'numerical_columns': int(sum(1 for t in analysis['data_types'].values() if t == 'numerical')),
            'categorical_columns': int(sum(1 for t in analysis['data_types'].values() if t == 'categorical')),
            'datetime_columns': int(sum(1 for t in analysis['data_types'].values() if t == 'datetime'))
        }
        
        # Convert missing_data values to native types
        for col in analysis['missing_data']:
            analysis['missing_data'][col] = {
                'count': self.convert_to_native_type(analysis['missing_data'][col]['count']),
                'percent': self.convert_to_native_type(analysis['missing_data'][col]['percent'])
            }
        
        # Convert shape values to native types
        analysis['shape'] = {
            'rows': int(analysis['shape']['rows']),
            'columns': int(analysis['shape']['columns'])
        }
        
        return analysis

