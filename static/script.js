let myChart = null;

document.getElementById("analyzeBtn").addEventListener("click", () => {
  const fileInput = document.getElementById("csvFile");
  const file = fileInput.files[0];
  const resultDiv = document.getElementById("result");
  const errorDiv = document.getElementById("error");
  errorDiv.innerHTML = "";
  if (!file) {
    errorDiv.innerHTML = "Please upload a CSV file.";
    return;
  }

  const formData = new FormData();
  formData.append("file", file);

  fetch("/analyze", {
    method: "POST",
    body: formData
  })
  .then(response => response.json())
  .then(data => {
    if (data.error) {
      errorDiv.innerHTML = data.error;
      return;
    }

    resultDiv.style.display = "block";
    document.getElementById("rows").innerText = data.rows;
    document.getElementById("cols").innerText = data.cols;
    document.getElementById("duplicates").innerText = data.duplicates;
    document.getElementById("outliers").innerText = data.outliers;
    document.getElementById("score").innerText = data.score + "/100";

    const recsDiv = document.getElementById("recs");
    recsDiv.innerHTML = "<h4>Recommendations:</h4><ul>" +
      data.recs.map(r => `<li>${r}</li>`).join('') + "</ul>";

    const ctx = document.getElementById("missingChart");

    if (myChart) {
      myChart.destroy();
    }

    myChart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: Object.keys(data.missing),
        datasets: [{
          label: "Missing Values",
          data: Object.values(data.missing),
          backgroundColor: "#36A2EB"
        }]
      },
      options: {
        responsive: true,
        scales: {
          y: { beginAtZero: true }
        }
      }
    });
  })
  .catch(err => {
    errorDiv.innerHTML = "Error analyzing file: " + err;
  });
});
