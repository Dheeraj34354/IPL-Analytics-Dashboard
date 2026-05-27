/**
 * IPL Analytics Dashboard - Main Frontend Script
 */

document.addEventListener('DOMContentLoaded', function () {
    // 1. Mobile Sidebar Toggle Handler
    const toggleBtn = document.querySelector('.mobile-nav-toggle');
    const sidebar = document.querySelector('.sidebar');

    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener('click', function () {
            sidebar.classList.toggle('open');
            // Toggle icon classes
            const icon = toggleBtn.querySelector('i');
            if (sidebar.classList.contains('open')) {
                icon.classList.remove('fa-bars');
                icon.classList.add('fa-times');
            } else {
                icon.classList.remove('fa-times');
                icon.classList.add('fa-bars');
            }
        });
    }

    // Close sidebar on menu clicks for mobile viewports
    document.querySelectorAll('.sidebar-link').forEach(link => {
        link.addEventListener('click', () => {
            if (sidebar && sidebar.classList.contains('open')) {
                sidebar.classList.remove('open');
                if (toggleBtn) {
                    const icon = toggleBtn.querySelector('i');
                    icon.classList.remove('fa-times');
                    icon.classList.add('fa-bars');
                }
            }
        });
    });

    // 2. Automatically submit filter forms on select change
    const autoSubmitSelects = document.querySelectorAll('.auto-submit-select');
    autoSubmitSelects.forEach(select => {
        select.addEventListener('change', function () {
            // Find parent form and submit it
            const form = select.closest('form');
            if (form) {
                form.submit();
            }
        });
    });
});

/**
 * Render a Plotly chart from serialized JSON data.
 * @param {string} divId - The HTML element ID to render into.
 * @param {string} chartJson - The JSON-encoded string of the Plotly figure.
 */
function renderPlotlyChart(divId, chartJson) {
    if (!chartJson || chartJson.trim() === "") {
        console.warn(`Empty chart data provided for div: ${divId}`);
        const container = document.getElementById(divId);
        if (container) {
            container.innerHTML = `
                <div class="d-flex align-items-center justify-content-center h-100 min-vh-25">
                    <span class="text-muted"><i class="fas fa-chart-bar me-2"></i>No data available to display chart</span>
                </div>
            `;
            container.style.border = "1px dashed rgba(255,255,255,0.1)";
            container.style.borderRadius = "12px";
        }
        return;
    }

    try {
        const parsed = JSON.parse(chartJson);
        const config = {
            responsive: true,
            displaylogo: false,
            modeBarButtonsToRemove: ['select2d', 'lasso2d', 'zoomIn2d', 'zoomOut2d', 'autoScale2d', 'toggleSpikelines'],
            toImageButtonOptions: {
                format: 'png',
                filename: 'ipl_chart_export',
                height: 500,
                width: 700,
                scale: 2
            }
        };
        Plotly.newPlot(divId, parsed.data, parsed.layout, config);
    } catch (e) {
        console.error(`Failed to render Plotly chart in div: ${divId}`, e);
    }
}

/**
 * Debounce helper function to throttle API requests.
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Dynamic Live Search for Batsmen page.
 */
function initBatsmanSearch(season, team) {
    const searchInput = document.getElementById('batsmanSearch');
    const tableBody = document.getElementById('batsmanTableBody');
    if (!searchInput || !tableBody) return;

    const performSearch = debounce(function (query) {
        // Show loading state
        tableBody.innerHTML = `<tr><td colspan="9" class="text-center py-4"><i class="fas fa-spinner fa-spin me-2"></i>Searching batsmen...</td></tr>`;

        // Fetch filtered results
        let url = `/api/search/batsmen?q=${encodeURIComponent(query)}`;
        if (season) url += `&season=${season}`;
        if (team) url += `&team=${team}`;

        fetch(url)
            .then(response => response.json())
            .then(res => {
                if (res.success && res.data.length > 0) {
                    let html = '';
                    res.data.forEach((bat, idx) => {
                        html += `
                            <tr>
                                <td>${idx + 1}</td>
                                <td class="fw-bold">${bat.Batsman}</td>
                                <td>${bat.Innings}</td>
                                <td class="text-info fw-bold">${bat.Runs}</td>
                                <td>${bat.Balls}</td>
                                <td class="text-success">${bat.Fours}</td>
                                <td class="text-warning">${bat.Sixes}</td>
                                <td>${bat.Average}</td>
                                <td>${bat.StrikeRate}</td>
                            </tr>
                        `;
                    });
                    tableBody.innerHTML = html;
                } else {
                    tableBody.innerHTML = `<tr><td colspan="9" class="text-center py-4 text-muted"><i class="fas fa-search-minus me-2"></i>No batsmen found matching "${query}"</td></tr>`;
                }
            })
            .catch(err => {
                console.error(err);
                tableBody.innerHTML = `<tr><td colspan="9" class="text-center py-4 text-danger"><i class="fas fa-exclamation-triangle me-2"></i>Error loading search results</td></tr>`;
            });
    }, 300);

    searchInput.addEventListener('input', (e) => performSearch(e.target.value));
}

/**
 * Dynamic Live Search for Bowlers page.
 */
function initBowlerSearch(season, team) {
    const searchInput = document.getElementById('bowlerSearch');
    const tableBody = document.getElementById('bowlerTableBody');
    if (!searchInput || !tableBody) return;

    const performSearch = debounce(function (query) {
        // Show loading state
        tableBody.innerHTML = `<tr><td colspan="10" class="text-center py-4"><i class="fas fa-spinner fa-spin me-2"></i>Searching bowlers...</td></tr>`;

        // Fetch filtered results
        let url = `/api/search/bowlers?q=${encodeURIComponent(query)}`;
        if (season) url += `&season=${season}`;
        if (team) url += `&team=${team}`;

        fetch(url)
            .then(response => response.json())
            .then(res => {
                if (res.success && res.data.length > 0) {
                    let html = '';
                    res.data.forEach((bowl, idx) => {
                        html += `
                            <tr>
                                <td>${idx + 1}</td>
                                <td class="fw-bold">${bowl.Bowler}</td>
                                <td>${bowl.Innings}</td>
                                <td class="text-danger fw-bold">${bowl.Wickets}</td>
                                <td>${bowl.Overs}</td>
                                <td>${bowl.RunsConceded}</td>
                                <td>${bowl.Economy}</td>
                                <td>${bowl.Average}</td>
                                <td>${bowl.StrikeRate}</td>
                                <td class="text-warning fw-bold">${bowl.BestBowling}</td>
                            </tr>
                        `;
                    });
                    tableBody.innerHTML = html;
                } else {
                    tableBody.innerHTML = `<tr><td colspan="10" class="text-center py-4 text-muted"><i class="fas fa-search-minus me-2"></i>No bowlers found matching "${query}"</td></tr>`;
                }
            })
            .catch(err => {
                console.error(err);
                tableBody.innerHTML = `<tr><td colspan="10" class="text-center py-4 text-danger"><i class="fas fa-exclamation-triangle me-2"></i>Error loading search results</td></tr>`;
            });
    }, 300);

    searchInput.addEventListener('input', (e) => performSearch(e.target.value));
}
