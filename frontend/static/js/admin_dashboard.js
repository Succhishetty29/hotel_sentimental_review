document.addEventListener('DOMContentLoaded', function() {
    const totalUsersCountEl = document.getElementById('totalUsersCount');
    if (totalUsersCountEl) {
        fetchAdminDashboardData();
    }
});

async function fetchAdminDashboardData() {
    const token = localStorage.getItem('token');
    if (!token) {
        window.location.href = 'login.html';
        return;
    }

    try {
        // Fetch Admin Summary
        const summaryResponse = await fetch(`${API_URL}/admin/dashboard`, {
            headers: { 'x-access-token': token }
        });
        const summaryData = await summaryResponse.json();

        // Fetch Users, Hotels, and Reviews count
        const usersResponse = await fetch(`${API_URL}/admin/users`, { headers: { 'x-access-token': token } });
        const hotelsResponse = await fetch(`${API_URL}/admin/hotels`, { headers: { 'x-access-token': token } });
        const reviewsResponse = await fetch(`${API_URL}/admin/reviews`, { headers: { 'x-access-token': token } });

        const users = await usersResponse.json();
        const hotels = await hotelsResponse.json();
        const reviews = await reviewsResponse.json();

        // Update Stats UI
        document.getElementById('totalUsersCount').textContent = users.length;
        document.getElementById('totalHotelsCount').textContent = hotels.length;
        document.getElementById('totalReviewsCount').textContent = reviews.length;
        
        const avgRating = reviews.length > 0 ? 
            (reviews.reduce((acc, r) => acc + r.rating, 0) / reviews.length).toFixed(1) : '0.0';
        document.getElementById('avgSystemRating').textContent = avgRating;

        // Populate Latest System Reviews Table (limit to 5)
        const latestTable = document.getElementById('latestSystemReviewsTable');
        latestTable.innerHTML = '';
        reviews.slice(0, 5).forEach(review => {
            const row = `
                <tr>
                    <td><span class="fw-bold">${review.hotel_name}</span></td>
                    <td><span class="text-muted">${review.username}</span></td>
                    <td><p class="small text-truncate mb-0" style="max-width: 250px;">${review.comment}</p></td>
                    <td><span class="badge bg-${getSentimentClass(review.sentiment)}">${review.sentiment}</span></td>
                    <td><span class="small text-muted">${new Date(review.created_at).toLocaleDateString()}</span></td>
                </tr>
            `;
            latestTable.innerHTML += row;
        });

        // Render Admin Charts
        renderSentimentChart(summaryData.sentiment_distribution);
        renderReviewsPerHotelChart(summaryData.reviews_per_hotel);

    } catch (error) {
        console.error('Admin Dashboard Error:', error);
    }
}

function getSentimentClass(sentiment) {
    if (sentiment === 'Positive') return 'success';
    if (sentiment === 'Negative') return 'danger';
    return 'secondary';
}

function renderSentimentChart(sentimentData) {
    const ctx = document.getElementById('sentimentChart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: Object.keys(sentimentData),
            datasets: [{
                label: 'Global Distribution',
                data: Object.values(sentimentData),
                backgroundColor: ['#4cc9f0', '#f72585', '#adb5bd'],
                borderRadius: 8,
                borderWidth: 0,
                maxBarThickness: 50
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { grid: { borderDash: [5, 5], drawBorder: false } },
                x: { grid: { display: false } }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });
}

function renderReviewsPerHotelChart(reviewsData) {
    const ctx = document.getElementById('reviewsPerHotelChart').getContext('2d');
    new Chart(ctx, {
        type: 'pie',
        data: {
            labels: Object.keys(reviewsData),
            datasets: [{
                data: Object.values(reviewsData),
                backgroundColor: [
                    '#4361ee', '#3f37c9', '#4895ef', '#4cc9f0', '#480ca8', '#560bad', '#7209b7', '#b5179e', '#f72585'
                ],
                hoverOffset: 20,
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'right', labels: { boxWidth: 15, padding: 15 } }
            }
        }
    });
}
