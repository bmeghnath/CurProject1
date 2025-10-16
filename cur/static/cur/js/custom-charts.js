document.addEventListener('DOMContentLoaded', function() {
  // Bar chart
  new Chart(
    document.getElementById('lenderChart').getContext('2d'),
    {
      type: 'bar',
      data: {
        labels: lenderLabels,
        datasets: [{
          label: 'Requests',
          data: lenderCounts,
          backgroundColor: 'rgba(21, 206, 61, 0.82)',
          borderColor:   'rgb(184, 194, 201)',
          borderWidth: 1
        }]
      },
      options: { scales: { y: { beginAtZero: true } } }
    }
  );

  // Pie chart
  new Chart(
    document.getElementById('statusChart').getContext('2d'),
    {
      type: 'pie',
      data: {
        labels: statusLabels,
        datasets: [{
          data: statusCounts,
          backgroundColor: [
            'rgba(255,  99, 132, 0.5)',
            'rgba(255, 205,  86, 0.5)',
            'rgba( 75, 192, 192, 0.5)',
            'rgba(153, 102, 255, 0.5)'
          ]
        }]
      }
    }
  );
});
