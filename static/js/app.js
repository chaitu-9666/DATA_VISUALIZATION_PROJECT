// Global state
let currentFilename = null;
let currentAnalysis = null;
let currentColumns = [];

// DOM elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const browseLink = document.getElementById('browseLink');
const uploadSection = document.getElementById('uploadSection');
const analysisSection = document.getElementById('analysisSection');
const visualizationSection = document.getElementById('visualizationSection');
const loadingOverlay = document.getElementById('loadingOverlay');
const errorMessage = document.getElementById('errorMessage');

// Event listeners
browseLink.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', handleFileSelect);

// Drag and drop
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
});

uploadArea.addEventListener('click', () => fileInput.click());

document.getElementById('uploadNewBtn').addEventListener('click', () => {
    resetApp();
});

document.getElementById('generateChartBtn').addEventListener('click', generateChart);

// File handling
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

async function handleFile(file) {
    if (!file.name.match(/\.(xlsx|xls|csv)$/i)) {
        showError('Please upload a valid Excel or CSV file');
        return;
    }

    showLoading();
    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            currentFilename = data.filename;
            currentAnalysis = data.analysis;
            currentColumns = Object.keys(data.analysis.columns);
            
            await loadDataPreview();
            displayAnalysis(data.analysis);
            setupVisualizationControls();
            
            uploadSection.style.display = 'none';
            analysisSection.style.display = 'block';
            visualizationSection.style.display = 'block';
        } else {
            showError(data.error || 'Failed to upload file');
        }
    } catch (error) {
        showError('Error uploading file: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function loadDataPreview() {
    try {
        const response = await fetch('/preview', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                filename: currentFilename,
                rows: 20
            })
        });

        const data = await response.json();
        if (data.success) {
            displayPreview(data.preview, data.columns);
        }
    } catch (error) {
        console.error('Error loading preview:', error);
    }
}

function displayPreview(preview, columns) {
    const tableContainer = document.getElementById('previewTable');
    
    if (preview.length === 0) {
        tableContainer.innerHTML = '<p>No data to display</p>';
        return;
    }

    let html = '<table><thead><tr>';
    columns.forEach(col => {
        html += `<th>${escapeHtml(col)}</th>`;
    });
    html += '</tr></thead><tbody>';

    preview.forEach(row => {
        html += '<tr>';
        columns.forEach(col => {
            const value = row[col];
            html += `<td>${escapeHtml(value !== null && value !== undefined ? value : '')}</td>`;
        });
        html += '</tr>';
    });

    html += '</tbody></table>';
    tableContainer.innerHTML = html;
}

function displayAnalysis(analysis) {
    // Overview
    const overviewContent = document.getElementById('overviewContent');
    overviewContent.innerHTML = `
        <div class="stat-item">
            <span class="stat-label">Total Rows:</span>
            <span class="stat-value">${analysis.shape.rows.toLocaleString()}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Total Columns:</span>
            <span class="stat-value">${analysis.shape.columns}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Numerical Columns:</span>
            <span class="stat-value">${analysis.summary.numerical_columns}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Categorical Columns:</span>
            <span class="stat-value">${analysis.summary.categorical_columns}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">DateTime Columns:</span>
            <span class="stat-value">${analysis.summary.datetime_columns}</span>
        </div>
    `;

    // Columns
    const columnsContent = document.getElementById('columnsContent');
    let columnsHtml = '';
    Object.entries(analysis.columns).forEach(([col, info]) => {
        const typeClass = `type-${info.type}`;
        columnsHtml += `
            <div class="stat-item">
                <span class="stat-label">
                    ${escapeHtml(col)}
                    <span class="type-badge ${typeClass}">${info.type}</span>
                </span>
                <span class="stat-value">${info.stats.count} values</span>
            </div>
        `;
    });
    columnsContent.innerHTML = columnsHtml;

    // Missing Data
    const missingContent = document.getElementById('missingContent');
    let missingHtml = '';
    Object.entries(analysis.missing_data)
        .filter(([_, data]) => data.count > 0)
        .sort((a, b) => b[1].count - a[1].count)
        .forEach(([col, data]) => {
            missingHtml += `
                <div class="stat-item">
                    <span class="stat-label">${escapeHtml(col)}</span>
                    <span class="stat-value">${data.count} (${data.percent.toFixed(1)}%)</span>
                </div>
            `;
        });
    
    if (missingHtml === '') {
        missingHtml = '<p style="color: #2ecc71; font-weight: bold;">No missing data! ✓</p>';
    }
    missingContent.innerHTML = missingHtml;
}

function setupVisualizationControls() {
    const columnSelect = document.getElementById('columnSelect');
    columnSelect.innerHTML = '';
    
    currentColumns.forEach(col => {
        const option = document.createElement('option');
        option.value = col;
        option.textContent = col;
        columnSelect.appendChild(option);
    });
}

async function generateChart() {
    const columnSelect = document.getElementById('columnSelect');
    const selectedColumns = Array.from(columnSelect.selectedOptions).map(opt => opt.value);
    
    if (selectedColumns.length === 0) {
        showError('Please select at least one column');
        return;
    }

    const chartType = document.getElementById('chartTypeSelect').value;
    const title = document.getElementById('chartTitle').value;
    const xLabel = document.getElementById('xLabel').value;
    const yLabel = document.getElementById('yLabel').value;
    const color = document.getElementById('colorPicker').value;

    const options = {
        title: title || undefined,
        xlabel: xLabel || undefined,
        ylabel: yLabel || undefined,
        colors: color
    };

    showLoading();

    try {
        const response = await fetch('/visualize', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                filename: currentFilename,
                columns: selectedColumns,
                chart_type: chartType,
                options: options
            })
        });

        const data = await response.json();

        if (data.success) {
            displayChart(data.chart);
        } else {
            showError(data.error || 'Failed to generate chart');
        }
    } catch (error) {
        showError('Error generating chart: ' + error.message);
    } finally {
        hideLoading();
    }
}

function displayChart(chartData) {
    const chartContainer = document.getElementById('chartContainer');
    
    if (chartData.error) {
        chartContainer.innerHTML = `<div class="error-message">${escapeHtml(chartData.error)}</div>`;
        return;
    }

    chartContainer.innerHTML = `
        <img src="data:image/png;base64,${chartData.image}" alt="Chart" />
    `;
}

function resetApp() {
    currentFilename = null;
    currentAnalysis = null;
    currentColumns = [];
    
    uploadSection.style.display = 'block';
    analysisSection.style.display = 'none';
    visualizationSection.style.display = 'none';
    
    fileInput.value = '';
    document.getElementById('chartContainer').innerHTML = 
        '<div class="chart-placeholder"><p>Select columns and click "Generate Chart" to create a visualization</p></div>';
}

function showLoading() {
    loadingOverlay.style.display = 'flex';
}

function hideLoading() {
    loadingOverlay.style.display = 'none';
}

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
    setTimeout(() => {
        errorMessage.style.display = 'none';
    }, 5000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

