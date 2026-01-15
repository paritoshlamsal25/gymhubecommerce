// Analytics Dashboard Charts Initialization
(function() {
    'use strict';
    
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initCharts);
    } else {
        initCharts();
    }
    
    function initCharts() {
        if (typeof Chart === 'undefined') {
            console.error('Chart.js is not loaded!');
            return;
        }
        
        // Default Chart Options
        Chart.defaults.font.family = "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif";
        Chart.defaults.color = '#666';
        
        const commonOptions = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: {
                        padding: 15,
                        font: { size: 12 }
                    }
                }
            }
        };
        
        // Get data from window object (set by template)
        const chartData = window.dashboardData || {};
        
        // 1. Category Distribution Doughnut Chart
        const categoryCanvas = document.getElementById('categoryChart');
        if (categoryCanvas) {
            const categoryLabels = chartData.categoryLabels || [];
            const categoryCounts = chartData.categoryCounts || [];
            
            if (categoryCounts.length > 0) {
                new Chart(categoryCanvas.getContext('2d'), {
                    type: 'doughnut',
                    data: {
                        labels: categoryLabels,
                        datasets: [{
                            data: categoryCounts,
                            backgroundColor: [
                                '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', 
                                '#9966FF', '#FF9F40', '#FF6384', '#C9CBCF'
                            ],
                            borderWidth: 3,
                            borderColor: '#fff'
                        }]
                    },
                    options: {
                        ...commonOptions,
                        plugins: {
                            ...commonOptions.plugins,
                            legend: { position: 'right' }
                        }
                    }
                });
            }
        }
        
        // 2. Stock Status Pie Chart
        const stockCanvas = document.getElementById('stockChart');
        if (stockCanvas) {
            const stockLabels = chartData.stockLabels || [];
            const stockCounts = chartData.stockCounts || [];
            
            new Chart(stockCanvas.getContext('2d'), {
                type: 'pie',
                data: {
                    labels: stockLabels,
                    datasets: [{
                        data: stockCounts,
                        backgroundColor: ['#28a745', '#ffc107', '#dc3545'],
                        borderWidth: 3,
                        borderColor: '#fff'
                    }]
                },
                options: {
                    ...commonOptions,
                    plugins: {
                        ...commonOptions.plugins,
                        legend: { position: 'bottom' }
                    }
                }
            });
        }
        
        // 3. Monthly Orders Line Chart
        const ordersCanvas = document.getElementById('ordersChart');
        if (ordersCanvas) {
            const monthLabels = chartData.monthLabels || [];
            const monthlyOrders = chartData.monthlyOrders || [];
            
            new Chart(ordersCanvas.getContext('2d'), {
                type: 'line',
                data: {
                    labels: monthLabels,
                    datasets: [{
                        label: 'Orders',
                        data: monthlyOrders,
                        borderColor: '#007bff',
                        backgroundColor: 'rgba(0, 123, 255, 0.1)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4,
                        pointRadius: 5,
                        pointBackgroundColor: '#007bff',
                        pointBorderColor: '#fff',
                        pointBorderWidth: 2
                    }]
                },
                options: {
                    ...commonOptions,
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: { stepSize: 1 }
                        }
                    },
                    plugins: {
                        ...commonOptions.plugins,
                        legend: { display: false }
                    }
                }
            });
        }
        
        // 4. Order Status Doughnut Chart
        const orderStatusCanvas = document.getElementById('orderStatusChart');
        if (orderStatusCanvas) {
            const orderLabels = chartData.orderLabels || [];
            const orderCounts = chartData.orderCounts || [];
            
            if (orderCounts.length > 0) {
                new Chart(orderStatusCanvas.getContext('2d'), {
                    type: 'doughnut',
                    data: {
                        labels: orderLabels,
                        datasets: [{
                            data: orderCounts,
                            backgroundColor: ['#17a2b8', '#28a745', '#007bff', '#dc3545'],
                            borderWidth: 3,
                            borderColor: '#fff'
                        }]
                    },
                    options: {
                        ...commonOptions,
                        plugins: {
                            ...commonOptions.plugins,
                            legend: { position: 'bottom' }
                        }
                    }
                });
            }
        }
        
        // 5. Top Products Horizontal Bar Chart
        const topProductsCanvas = document.getElementById('topProductsChart');
        if (topProductsCanvas) {
            const topProductNames = chartData.topProductNames || [];
            const topProductQuantities = chartData.topProductQuantities || [];
            
            if (topProductQuantities.length > 0) {
                new Chart(topProductsCanvas.getContext('2d'), {
                    type: 'bar',
                    data: {
                        labels: topProductNames,
                        datasets: [{
                            label: 'Quantity Ordered',
                            data: topProductQuantities,
                            backgroundColor: '#36A2EB',
                            borderColor: '#2E8BC0',
                            borderWidth: 2,
                            borderRadius: 6
                        }]
                    },
                    options: {
                        ...commonOptions,
                        indexAxis: 'y',
                        scales: {
                            x: {
                                beginAtZero: true,
                                ticks: { stepSize: 1 }
                            }
                        },
                        plugins: {
                            ...commonOptions.plugins,
                            legend: { display: false }
                        }
                    }
                });
            }
        }
        
        console.log('All charts initialized successfully!');
    }
})();
