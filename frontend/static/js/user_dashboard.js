document.addEventListener('DOMContentLoaded', function() {
    const totalReviewsEl = document.getElementById('totalReviews');
    if (totalReviewsEl) {
        fetchUserDashboardData();
    }
});

async function fetchUserDashboardData() {
    const token = localStorage.getItem('token');
    if (!token) {
        window.location.href = 'login.html';
        return;
    }

    try {
        const response = await fetch(`${API_URL}/user/reviews`, {
            headers: { 'x-access-token': token }
        });

        if (!response.ok) throw new Error('Failed to fetch dashboard data');

        const reviews = await response.json();
        
        // Calculate Stats
        const total = reviews.length;
        const avgRating = total > 0 ? (reviews.reduce((acc, r) => acc + r.rating, 0) / total).toFixed(1) : '0.0';
        const positive = reviews.filter(r => r.sentiment && r.sentiment.toLowerCase() === 'positive').length;
        const negative = reviews.filter(r => r.sentiment && r.sentiment.toLowerCase() === 'negative').length;
        const neutral = reviews.filter(r => r.sentiment && r.sentiment.toLowerCase() === 'neutral').length;

        // Update UI Stats
        document.getElementById('totalReviews').textContent = total;
        document.getElementById('avgRating').textContent = avgRating;
        document.getElementById('positiveCount').textContent = positive;
        document.getElementById('negativeCount').textContent = negative;

        // Populate Table
        const recentTable = document.getElementById('recentReviewsTable');
        recentTable.innerHTML = '';
        reviews.slice(0, 5).forEach(review => {
            const row = `
                <tr>
                    <td><span class="fw-bold text-primary">${review.hotel_name}</span></td>
                    <td><span class="badge bg-info text-white">${review.rating}/5</span></td>
                    <td><p class="small text-truncate mb-0" style="max-width: 300px;">${review.comment}</p></td>
                    <td><span class="badge bg-${getSentimentClass(review.sentiment)}">${review.sentiment}</span></td>
                    <td><span class="small text-muted">${new Date(review.created_at).toLocaleDateString()}</span></td>
                </tr>
            `;
            recentTable.innerHTML += row;
        });

        // Render Charts
        renderOverallDistribution(positive, negative, neutral);
        renderStackedBarChart(reviews);
        renderHotelPerformanceChart(reviews);

    } catch (error) {
        console.error('Dashboard Error:', error);
    }
}

function getSentimentClass(sentiment) {
    if (!sentiment) return 'secondary';
    const s = sentiment.toLowerCase();
    if (s === 'positive') return 'success';
    if (s === 'negative') return 'danger';
    return 'secondary';
}

function renderOverallDistribution(pos, neg, neu) {
    const canvas = document.getElementById('sentimentChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Positive', 'Negative', 'Neutral'],
            datasets: [{
                data: [pos, neg, neu],
                backgroundColor: ['#4cc9f0', '#f72585', '#adb5bd'],
                hoverOffset: 15,
                borderRadius: 5,
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom', labels: { usePointStyle: true, padding: 20 } },
                title: { display: false }
            },
            cutout: '70%'
        }
    });
}

function renderStackedBarChart(reviews) {
    const canvas = document.getElementById('stackedBarChart');
    if (!canvas) return;
    
    const sortedReviews = [...reviews].sort((a, b) => new Date(a.created_at) - new Date(b.created_at));
    const monthlyData = {};
    
    sortedReviews.forEach(r => {
        const date = new Date(r.created_at);
        const month = date.toLocaleString('default', { month: 'short', year: 'numeric' });
        if (!monthlyData[month]) monthlyData[month] = { pos: 0, neg: 0, neu: 0 };
        const s = r.sentiment ? r.sentiment.toLowerCase() : 'neutral';
        if (s === 'positive') monthlyData[month].pos++;
        else if (s === 'negative') monthlyData[month].neg++;
        else monthlyData[month].neu++;
    });

    const labels = Object.keys(monthlyData);
    
    new Chart(canvas.getContext('2d'), {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                { label: 'Positive', data: labels.map(m => monthlyData[m].pos), backgroundColor: '#4cc9f0' },
                { label: 'Neutral', data: labels.map(m => monthlyData[m].neu), backgroundColor: '#adb5bd' },
                { label: 'Negative', data: labels.map(m => monthlyData[m].neg), backgroundColor: '#f72585' }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { stacked: true, grid: { display: false } },
                y: { stacked: true, beginAtZero: true }
            },
            plugins: {
                legend: { position: 'top', labels: { usePointStyle: true } }
            }
        }
    });
}

function renderHotelPerformanceChart(reviews) {
    const canvas = document.getElementById('hotelPerformanceChart');
    if (!canvas) return;

    const hotelStats = {};
    reviews.forEach(r => {
        if (!hotelStats[r.hotel_name]) hotelStats[r.hotel_name] = { pos: 0, neg: 0, total: 0 };
        hotelStats[r.hotel_name].total++;
        if (r.sentiment && r.sentiment.toLowerCase() === 'positive') hotelStats[r.hotel_name].pos++;
        if (r.sentiment && r.sentiment.toLowerCase() === 'negative') hotelStats[r.hotel_name].neg++;
    });

    // Calculate positive percentage for each hotel
    const hotelNames = Object.keys(hotelStats);
    const performanceData = hotelNames.map(name => {
        return (hotelStats[name].pos / hotelStats[name].total) * 100;
    });

    new Chart(canvas.getContext('2d'), {
        type: 'bar',
        data: {
            labels: hotelNames,
            datasets: [{
                label: 'Sentiment Score (% Positive)',
                data: performanceData,
                backgroundColor: '#4361ee',
                borderRadius: 5
            }]
        },
        options: {
            indexAxis: 'y', // Makes it a horizontal bar chart
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { beginAtZero: true, max: 100, title: { display: true, text: 'Percentage (%)' } },
                y: { grid: { display: false } }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });
}
