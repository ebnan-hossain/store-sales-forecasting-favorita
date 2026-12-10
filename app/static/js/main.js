
// ==============================
// Load Dashboard Input Options
// ==============================

async function loadInputOptions() {

    const storeSelect = document.getElementById('store-nbr');
    const familySelect = document.getElementById('family');
    const dateSelect = document.getElementById('forecast-date');
    const promotionInput = document.getElementById('onpromotion');

    try {

        const response = await fetch('/api/options');

        if (!response.ok) {
            throw new Error('Unable to load dashboard options.');
        }

        const options = await response.json();


        // Populate store options.
        storeSelect.innerHTML = '<option value="">Select a store</option>';

        options.stores.forEach(store => {

            const option = document.createElement('option');

            option.value = store;
            option.textContent = `Store ${store}`;

            storeSelect.appendChild(option);

        });


        // Populate product family options.
        familySelect.innerHTML = '<option value="">Select a product family</option>';

        options.families.forEach(family => {

            const option = document.createElement('option');

            option.value = family;
            option.textContent = family;

            familySelect.appendChild(option);

        });


        // Populate forecast date options.
        dateSelect.innerHTML = '<option value="">Select a date</option>';

        options.dates.forEach(date => {

            const option = document.createElement('option');

            option.value = date;
            option.textContent = date;

            dateSelect.appendChild(option);

        });


        // Set promotion quantity limits.
        promotionInput.min = options.promotion_min;
        promotionInput.max = options.promotion_max;

    } catch (error) {

        console.error('Input loading error:', error);

        storeSelect.innerHTML = '<option value="">Unable to load options</option>';
        familySelect.innerHTML = '<option value="">Unable to load options</option>';
        dateSelect.innerHTML = '<option value="">Unable to load options</option>';

    }

}


// Load options when the page is ready.
document.addEventListener('DOMContentLoaded', loadInputOptions);



// ==============================
// Handle Prediction Submission
// ==============================

const predictionForm = document.getElementById('prediction-form');

predictionForm.addEventListener('submit', async function (event) {

    event.preventDefault();

    const predictButton = document.getElementById('predict-button');
    const errorMessage = document.getElementById('form-error');

    const resultPlaceholder = document.getElementById('result-placeholder');
    const predictionResult = document.getElementById('prediction-result');

    const predictedSales = document.getElementById('predicted-sales');
    const predictionDetails = document.getElementById('prediction-details');


    // Clear previous errors.
    errorMessage.textContent = '';

    // Collect form inputs.
    const storeNbr = Number(document.getElementById('store-nbr').value);
    const family = document.getElementById('family').value;
    const forecastDate = document.getElementById('forecast-date').value;
    const onpromotion = Number(document.getElementById('onpromotion').value);


    // Validate inputs.
    if (
        !storeNbr ||
        !family ||
        !forecastDate ||
        !Number.isInteger(onpromotion) ||
        onpromotion < 0 ||
        onpromotion > 646
    ) {
        errorMessage.textContent = 'Please provide valid values for all inputs.';
        return;
    }


    // Prepare request data.
    const requestData = {
        store_nbr: storeNbr,
        family: family,
        forecast_date: forecastDate,
        onpromotion: onpromotion
    };


    try {

        // Show loading feedback.
        resultPlaceholder.hidden = false;
        predictionResult.hidden = true;

        resultPlaceholder.textContent = 'Generating prediction. Please wait...';
        // Disable button while prediction is running.
        predictButton.disabled = true;
        predictButton.textContent = 'Generating...';

        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(
                result.error || 'Unable to generate prediction.'
            );
        }


        // Display prediction result.
        predictedSales.textContent = result.predicted_sales.toFixed(4);


        // Save the prediction in history.
        const historyRecord = {
            id: Date.now(),
            store_nbr: storeNbr,
            family: family,
            forecast_date: forecastDate,
            onpromotion: onpromotion,
            predicted_sales: result.predicted_sales,
            prediction_date: new Date().toISOString()
        };

        predictionHistory.push(historyRecord);

        saveHistory(predictionHistory);
        renderHistory();


        predictionDetails.textContent =
            `Store ${storeNbr} | ${family} | ${forecastDate} | ` +
            `${onpromotion} items on promotion`;

        resultPlaceholder.hidden = true;
        predictionResult.hidden = false;
        // Update all analytics charts using the same input values.
        updateAnalyticsCharts(
            storeNbr,
            family,
            forecastDate,
            onpromotion
        );


    } catch (error) {

        console.error('Prediction error:', error);

        errorMessage.textContent = error.message;

        resultPlaceholder.hidden = false;
        predictionResult.hidden = true;

        resultPlaceholder.textContent =
            'Prediction could not be generated. Please try again.';

    } finally {

        // Restore button.
        predictButton.disabled = false;
        predictButton.textContent = 'Generate Prediction';

    }

});


// ==============================
// Prediction History Storage
// ==============================

const HISTORY_KEY = 'storeSalesPredictionHistory';


// Retrieve saved prediction history.
function loadHistory() {

    try {

        const savedHistory = localStorage.getItem(HISTORY_KEY);

        return savedHistory ? JSON.parse(savedHistory) : [];

    } catch (error) {

        console.error('History loading error:', error);

        return [];

    }

}


// Save prediction history.
function saveHistory(history) {

    localStorage.setItem(
        HISTORY_KEY,
        JSON.stringify(history)
    );

}


// Initialize history.
let predictionHistory = loadHistory();



// ==============================
// Display Prediction History
// ==============================

function renderHistory() {

    const historyList = document.getElementById('history-list');
    const emptyHistory = document.getElementById('empty-history');

    // Clear previously displayed records.
    historyList.replaceChildren();

    // Display empty message when no records exist.
    if (predictionHistory.length === 0) {

        emptyHistory.hidden = false;

        updatePredictionChart();
        updateFamilyChart();

        return;

    }

    emptyHistory.hidden = true;


    // Display each saved prediction.
    predictionHistory.forEach(record => {

        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';

        const details = document.createElement('div');
        details.className = 'history-details';

        const prediction = document.createElement('p');
        const predictionLabel = document.createElement('strong');

        predictionLabel.textContent =
            `Predicted Sales: ${Number(record.predicted_sales).toFixed(4)}`;

        prediction.appendChild(predictionLabel);


        const inputs = document.createElement('p');

        inputs.textContent =
            `Store ${record.store_nbr} | ${record.family} | ` +
            `${record.forecast_date} | ${record.onpromotion} items on promotion`;


        const timestamp = document.createElement('p');

        timestamp.textContent =
            `Generated: ${new Date(record.prediction_date).toLocaleString()}`;


        details.appendChild(prediction);
        details.appendChild(inputs);
        details.appendChild(timestamp);

        historyItem.appendChild(details);

        // Create individual delete button.
        const deleteButton = document.createElement('button');

        deleteButton.textContent = 'Delete';
        deleteButton.className = 'delete-history-button';
        deleteButton.type = 'button';

        deleteButton.addEventListener('click', function () {

            predictionHistory = predictionHistory.filter(
                item => item.id !== record.id
            );

            saveHistory(predictionHistory);

            renderHistory();

        });

        historyItem.appendChild(deleteButton);


        historyList.appendChild(historyItem);

    });


    // Update both charts.
    updatePredictionChart();
    updateFamilyChart();

}



// ==============================
// Clear All Prediction History
// ==============================

const clearHistoryButton = document.getElementById(
    'clear-history-button'
);

clearHistoryButton.addEventListener('click', function () {

    if (predictionHistory.length === 0) {
        return;
    }

    const confirmed = confirm(
        `Are you sure you want to delete all ${predictionHistory.length} prediction records?`
    );

    if (!confirmed) {
        return;
    }

    predictionHistory = [];

    saveHistory(predictionHistory);

    renderHistory();

});




// ==============================
// Chart Theme Configuration
// ==============================

function getChartTheme() {
    const isDarkMode = document.body.classList.contains('dark-mode');

    return {
        textColor: isDarkMode ? '#cbd5e1' : '#596773',
        gridColor: isDarkMode ? '#374151' : '#e5e9ee'
    };
}

// ==============================
// Initialize Chart.js Charts
// ==============================

// Prediction history chart.
const predictionChart = new Chart(
    document.getElementById('prediction-chart'),
    {
        type: 'line',

        data: {
            labels: [],
            datasets: [{
                label: 'Predicted Sales',
                data: [],
                borderWidth: 2,
                tension: 0.3
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    labels: {
                        color: getChartTheme().textColor
                    }
                }
            },

            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Predicted Sales',
                        color: getChartTheme().textColor
                    },
                    ticks: {
                        color: getChartTheme().textColor
                    },
                    grid: {
                        color: getChartTheme().gridColor
                    },
                },

                x: {
                    title: {
                        display: true,
                        text: 'Prediction Number',
                        color: getChartTheme().textColor
                    },
                    ticks: {
                        color: getChartTheme().textColor
                    },
                    grid: {
                        color: getChartTheme().gridColor
                    },
                }
            }
        }
    }
);


// Product family comparison chart.
const familyChart = new Chart(
    document.getElementById('family-chart'),
    {
        type: 'bar',

        data: {
            labels: [],
            datasets: [{
                label: 'Average Predicted Sales',
                data: [],
                borderWidth: 1
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    labels: {
                        color: getChartTheme().textColor
                    }
                }
            },

            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Average Predicted Sales',
                        color: getChartTheme().textColor
                    },
                    ticks: {
                        color: getChartTheme().textColor
                    },
                    grid: {
                        color: getChartTheme().gridColor
                    },
                },
                x: {
                    ticks: {
                        color: getChartTheme().textColor
                    },
                    grid: {
                        color: getChartTheme().gridColor
                    }
                }
            }
        }
    }
);

// Store-wise sales comparison chart.
const storeComparisonChart = new Chart(
    document.getElementById('store-comparison-chart'),
    {
        type: 'bar',

        data: {
            labels: [],
            datasets: [{
                label: 'Predicted Sales',
                data: [],
                borderWidth: 1
            }]
        },

        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    labels: {
                        color: getChartTheme().textColor
                    }
                }
            },

            scales: {
                x: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Predicted Sales',
                        color: getChartTheme().textColor
                    },
                    ticks: {
                        color: getChartTheme().textColor
                    },
                    grid: {
                        color: getChartTheme().gridColor
                    }
                },

                y: {
                    title: {
                        display: true,
                        text: 'Store Number',
                        color: getChartTheme().textColor
                    },
                    ticks: {
                        color: getChartTheme().textColor
                    },
                    grid: {
                        color: getChartTheme().gridColor
                    }
                }
            }
        }
    }
);

// All-families promotion analysis chart.
const allFamilyPromotionChart = new Chart(
    document.getElementById('all-family-promotion-chart'),
    {
        type: 'bar',

        data: {
            labels: [],
            datasets: []
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            interaction: {
                mode: 'nearest',
                intersect: false
            },

            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        color: getChartTheme().textColor
                    }
                }
            },

            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Product Family',
                        color: getChartTheme().textColor
                    },
                    ticks: {
                        color: getChartTheme().textColor
                    },
                    grid: {
                        color: getChartTheme().gridColor
                    }
                },

                y: {
                    title: {
                        display: true,
                        text: 'Change in Predicted Sales',
                        color: getChartTheme().textColor
                    },
                    ticks: {
                        color: getChartTheme().textColor
                    },
                    grid: {
                        color: getChartTheme().gridColor
                    }
                }
            }
        }
    }
);

// Individual-family promotion analysis chart.
const individualFamilyPromotionChart = new Chart(
    document.getElementById('individual-family-promotion-chart'),
    {
        type: 'line',

        data: {
            labels: [],
            datasets: [{
                label: 'Predicted Sales',
                data: [],
                borderWidth: 2,
                tension: 0.3,
                pointRadius: 3
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            interaction: {
                mode: 'nearest',
                intersect: false
            },

            plugins: {
                legend: {
                    labels: {
                        color: getChartTheme().textColor
                    }
                }
            },

            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Promotion Quantity',
                        color: getChartTheme().textColor
                    },
                    ticks: {
                        color: getChartTheme().textColor
                    },
                    grid: {
                        color: getChartTheme().gridColor
                    }
                },

                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Predicted Sales',
                        color: getChartTheme().textColor
                    },
                    ticks: {
                        color: getChartTheme().textColor
                    },
                    grid: {
                        color: getChartTheme().gridColor
                    }
                }
            }
        }
    }
);

let analyticsRequestId = 0;
// ==============================
// Update Analytics Charts
// ==============================


async function updateAnalyticsCharts(
    storeNbr,
    family,
    forecastDate,
    onpromotion
) {
    // Identify the latest analytics request.
    const requestId = ++analyticsRequestId;

    // Send a POST request to an analytics endpoint.
    async function fetchAnalytics(url, requestData) {

        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(
                result.error || 'Unable to load analytics data.'
            );
        }

        return result;

    }


    // Prepare the three analytics requests.
    const requests = await Promise.allSettled([



        // Store-wise sales comparison.
        fetchAnalytics('/api/analytics/stores', {
            family: family,
            forecast_date: forecastDate,
            onpromotion: onpromotion,
            show_all: false
        }),

        // Promotion analysis across all families.
        fetchAnalytics('/api/analytics/promotion/all-families', {
            store_nbr: storeNbr,
            forecast_date: forecastDate,
            onpromotion: onpromotion
        }),

        // Promotion analysis for the selected family.
        fetchAnalytics('/api/analytics/promotion/individual-family', {
            store_nbr: storeNbr,
            family: family,
            forecast_date: forecastDate,
            onpromotion: onpromotion
        })

    ]);
    // Ignore results if a newer analytics request has started.
    if (requestId !== analyticsRequestId) {
        return;
    }

    // Update Store-wise Sales Comparison.
    if (requests[0].status === 'fulfilled') {

        const results = requests[0].value.results;

        storeComparisonChart.data.labels = results.map(
            item => `Store ${item.store_nbr}`
        );

        storeComparisonChart.data.datasets[0].data = results.map(
            item => item.predicted_sales
        );

        storeComparisonChart.update();

    } else {

        console.error(
            'Store comparison chart error:',
            requests[0].reason
        );

    }



    // All-families Promotion Analysis.
    if (requests[1].status === 'fulfilled') {

        const results = requests[1].value.results;

        if (results.length > 0) {

            allFamilyPromotionChart.data.labels = results.map(
                item => item.family
            );

            allFamilyPromotionChart.data.datasets = [
                {
                    label: 'Change in Predicted Sales',
                    data: results.map(
                        item => item.sales_change
                    ),
                    borderWidth: 1
                }
            ];

            allFamilyPromotionChart.update();

        }

    } else {

        console.error(
            'All-families promotion chart error:',
            requests[1].reason
        );

    }


    // Individual-family Promotion Analysis.
    if (requests[2].status === 'fulfilled') {

        const results = requests[2].value.results;

        individualFamilyPromotionChart.data.labels = results.map(
            item => item.onpromotion
        );

        individualFamilyPromotionChart.data.datasets[0].label =
            `${family} — Predicted Sales`;

        individualFamilyPromotionChart.data.datasets[0].data =
            results.map(item => item.predicted_sales);

        individualFamilyPromotionChart.data.datasets[0].pointRadius =
            results.map(
                item => item.onpromotion === onpromotion ? 6 : 3
            );

        individualFamilyPromotionChart.update();

    } else {

        console.error(
            'Individual-family promotion chart error:',
            requests[2].reason
        );

    }

}


// ==============================
// Update Prediction History Chart
// ==============================

function updatePredictionChart() {

    const sortedHistory = [...predictionHistory].sort(
        (a, b) => new Date(a.prediction_date) - new Date(b.prediction_date)
    );

    const labels = sortedHistory.map(
        (_, index) => `Prediction ${index + 1}`
    );

    const values = sortedHistory.map(
        record => Number(record.predicted_sales)
    );

    predictionChart.data.labels = labels;

    predictionChart.data.datasets[0].data = values;

    predictionChart.update();

}



// ==============================
// Update Product Family Chart
// ==============================

function updateFamilyChart() {

    const familyTotals = {};

    const familyCounts = {};


    // Calculate total predicted sales and record count per family.
    predictionHistory.forEach(record => {

        const family = record.family;
        const sales = Number(record.predicted_sales);

        familyTotals[family] = (familyTotals[family] || 0) + sales;

        familyCounts[family] = (familyCounts[family] || 0) + 1;

    });


    // Calculate average predicted sales per family.
    const families = Object.keys(familyTotals).sort();

    const averages = families.map(family => {

        return familyTotals[family] / familyCounts[family];

    });


    // Update the bar chart.
    familyChart.data.labels = families;

    familyChart.data.datasets[0].data = averages;

    familyChart.update();

}


// Apply the current theme to both charts.
function applyChartTheme() {

    const theme = getChartTheme();

    [predictionChart,
        familyChart,
        storeComparisonChart,
        allFamilyPromotionChart,
        individualFamilyPromotionChart].forEach(chart => {

            if (chart.options.plugins.legend) {
                chart.options.plugins.legend.labels.color = theme.textColor;
            }

            Object.values(chart.options.scales).forEach(scale => {

                scale.ticks.color = theme.textColor;
                scale.grid.color = theme.gridColor;

                if (scale.title) {
                    scale.title.color = theme.textColor;
                }

            });

            chart.update();

        });

}
// Initialize prediction history and charts.
renderHistory();


// Dark mode toggle
const themeToggle = document.getElementById('theme-toggle');

// Restore the saved theme
const savedTheme = localStorage.getItem('dashboardTheme');

if (savedTheme === 'dark') {
    document.body.classList.add('dark-mode');
    themeToggle.textContent = 'Light Mode';
}

// Toggle between light and dark modes
themeToggle.addEventListener('click', () => {
    document.body.classList.toggle('dark-mode');

    const isDarkMode = document.body.classList.contains('dark-mode');

    themeToggle.textContent = isDarkMode ? 'Light Mode' : 'Dark Mode';

    localStorage.setItem(
        'dashboardTheme',
        isDarkMode ? 'dark' : 'light'
    );
    applyChartTheme();
});

// Apply the saved theme to charts on page load.
applyChartTheme();
