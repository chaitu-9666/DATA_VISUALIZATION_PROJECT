import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import io
import base64
from utils.data_analyzer import DataAnalyzer

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['font.size'] = 10

class ChartGenerator:
    def __init__(self, df):
        self.df = df.copy()
        self.analyzer = DataAnalyzer(df)
    
    def chart_to_base64(self, fig):
        """Convert matplotlib figure to base64 string"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close(fig)
        return img_base64
    
    def generate_bar_chart(self, columns, options):
        """Generate bar chart"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        col = columns[0] if columns else self.df.columns[0]
        value_counts = self.df[col].value_counts().head(20)
        
        colors = options.get('colors', sns.color_palette("husl", len(value_counts)))
        if isinstance(colors, str):
            colors = [colors] * len(value_counts)
        
        bars = ax.bar(range(len(value_counts)), value_counts.values, color=colors[:len(value_counts)])
        ax.set_xticks(range(len(value_counts)))
        ax.set_xticklabels(value_counts.index, rotation=45, ha='right')
        
        ax.set_xlabel(options.get('xlabel', col))
        ax.set_ylabel(options.get('ylabel', 'Count'))
        ax.set_title(options.get('title', f'Distribution of {col}'))
        
        plt.tight_layout()
        return self.chart_to_base64(fig)
    
    def generate_line_chart(self, columns, options):
        """Generate line chart for time series"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Find datetime column
        datetime_col = None
        value_cols = []
        
        for col in columns:
            if self.analyzer.infer_column_type(col) == 'datetime':
                datetime_col = col
            elif self.analyzer.infer_column_type(col) == 'numerical':
                value_cols.append(col)
        
        if not datetime_col:
            # Use index if no datetime column
            x_data = range(len(self.df))
            x_label = 'Index'
        else:
            x_data = pd.to_datetime(self.df[datetime_col])
            x_label = datetime_col
        
        colors = options.get('colors', sns.color_palette("husl", len(value_cols)))
        if isinstance(colors, str):
            colors = [colors]
        
        for i, col in enumerate(value_cols):
            color = colors[i % len(colors)] if isinstance(colors, list) else colors
            ax.plot(x_data, self.df[col], label=col, color=color, linewidth=2)
        
        ax.set_xlabel(options.get('xlabel', x_label))
        ax.set_ylabel(options.get('ylabel', 'Value'))
        ax.set_title(options.get('title', 'Time Series'))
        if len(value_cols) > 1:
            ax.legend()
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        return self.chart_to_base64(fig)
    
    def generate_pie_chart(self, columns, options):
        """Generate pie chart"""
        fig, ax = plt.subplots(figsize=(10, 8))
        
        col = columns[0] if columns else self.df.columns[0]
        value_counts = self.df[col].value_counts().head(10)
        
        colors = options.get('colors', sns.color_palette("husl", len(value_counts)))
        if isinstance(colors, str):
            colors = [colors] * len(value_counts)
        
        ax.pie(value_counts.values, labels=value_counts.index, autopct='%1.1f%%',
               colors=colors[:len(value_counts)], startangle=90)
        ax.set_title(options.get('title', f'Proportion of {col}'))
        
        plt.tight_layout()
        return self.chart_to_base64(fig)
    
    def generate_box_plot(self, columns, options):
        """Generate box plot"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        data_to_plot = []
        labels = []
        
        for col in columns:
            if self.analyzer.infer_column_type(col) == 'numerical':
                data_to_plot.append(self.df[col].dropna())
                labels.append(col)
        
        if not data_to_plot:
            col = self.df.select_dtypes(include=[np.number]).columns[0]
            data_to_plot = [self.df[col].dropna()]
            labels = [col]
        
        bp = ax.boxplot(data_to_plot, labels=labels, patch_artist=True)
        
        colors = options.get('colors', sns.color_palette("husl", len(bp['boxes'])))
        if isinstance(colors, str):
            colors = [colors] * len(bp['boxes'])
        
        for patch, color in zip(bp['boxes'], colors[:len(bp['boxes'])]):
            patch.set_facecolor(color)
        
        ax.set_ylabel(options.get('ylabel', 'Value'))
        ax.set_title(options.get('title', 'Box Plot'))
        plt.xticks(rotation=45)
        plt.tight_layout()
        return self.chart_to_base64(fig)
    
    def generate_histogram(self, columns, options):
        """Generate histogram"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        col = columns[0] if columns else None
        if not col:
            num_cols = self.df.select_dtypes(include=[np.number]).columns
            if len(num_cols) == 0:
                raise ValueError("No numerical columns available for histogram")
            col = num_cols[0]
        
        data = self.df[col].dropna()
        if len(data) == 0:
            raise ValueError(f"Column '{col}' has no valid data")
        
        bins = options.get('bins', min(30, len(data)))
        color = options.get('colors', sns.color_palette("husl", 1)[0])
        if isinstance(color, list):
            color = color[0]
        
        ax.hist(data, bins=bins, color=color, edgecolor='black', alpha=0.7)
        ax.set_xlabel(options.get('xlabel', col))
        ax.set_ylabel(options.get('ylabel', 'Frequency'))
        ax.set_title(options.get('title', f'Distribution of {col}'))
        
        plt.tight_layout()
        return self.chart_to_base64(fig)
    
    def generate_scatter_plot(self, columns, options):
        """Generate scatter plot"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        if len(columns) >= 2:
            x_col = columns[0]
            y_col = columns[1]
        else:
            num_cols = self.df.select_dtypes(include=[np.number]).columns
            x_col = num_cols[0] if len(num_cols) > 0 else self.df.columns[0]
            y_col = num_cols[1] if len(num_cols) > 1 else num_cols[0]
        
        color = options.get('colors', sns.color_palette("husl", 1)[0])
        if isinstance(color, list):
            color = color[0]
        
        ax.scatter(self.df[x_col], self.df[y_col], alpha=0.6, color=color, s=50)
        ax.set_xlabel(options.get('xlabel', x_col))
        ax.set_ylabel(options.get('ylabel', y_col))
        ax.set_title(options.get('title', f'{x_col} vs {y_col}'))
        
        plt.tight_layout()
        return self.chart_to_base64(fig)
    
    def generate_chart(self, columns=None, chart_type='auto', options=None):
        """Generate chart based on type and columns"""
        if options is None:
            options = {}
        
        # Validate dataframe
        if self.df.empty:
            return {
                'error': 'Dataframe is empty. Please upload a file with data.',
                'type': chart_type
            }
        
        if columns is None or len(columns) == 0:
            columns = list(self.df.columns[:2])
        
        # Validate columns exist
        invalid_cols = [col for col in columns if col not in self.df.columns]
        if invalid_cols:
            return {
                'error': f'Invalid columns: {", ".join(invalid_cols)}',
                'type': chart_type
            }
        
        # Auto-detect chart type if needed
        if chart_type == 'auto':
            chart_type = self.analyzer.suggest_chart_type(columns)
        
        chart_functions = {
            'bar': self.generate_bar_chart,
            'line': self.generate_line_chart,
            'pie': self.generate_pie_chart,
            'box': self.generate_box_plot,
            'histogram': self.generate_histogram,
            'scatter': self.generate_scatter_plot
        }
        
        if chart_type not in chart_functions:
            chart_type = 'bar'
        
        try:
            chart_base64 = chart_functions[chart_type](columns, options)
            return {
                'type': chart_type,
                'image': chart_base64,
                'columns_used': columns
            }
        except Exception as e:
            return {
                'error': f'Error generating chart: {str(e)}',
                'type': chart_type
            }

