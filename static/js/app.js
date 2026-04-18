const chartRegistry = {};

function makeChart(key, canvasId, config) {
  if (chartRegistry[key]) {
    chartRegistry[key].destroy();
  }
  const ctx = document.getElementById(canvasId);
  chartRegistry[key] = new Chart(ctx, config);
}

function fmtNumber(value) {
  return new Intl.NumberFormat("en-US").format(value);
}

async function fetchJson(url, options = {}) {
  const res = await fetch(url, options);
  const payload = await res.json();
  if (!res.ok) {
    throw new Error(payload.error || "Request failed");
  }
  return payload;
}

function setupNavigation() {
  const buttons = document.querySelectorAll(".nav-btn");
  const sections = document.querySelectorAll(".content-section");

  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      const target = button.dataset.section;
      buttons.forEach((b) => b.classList.remove("active"));
      sections.forEach((s) => s.classList.remove("active"));
      button.classList.add("active");
      document.getElementById(target).classList.add("active");
    });
  });
}

async function loadOverview() {
  const overview = await fetchJson("/api/overview");

  document.getElementById("totalJobs").textContent = fmtNumber(overview.total_jobs);
  document.getElementById("averageSalary").textContent = "$" + fmtNumber(Math.round(overview.average_salary));
  document.getElementById("remotePercent").textContent = overview.remote_job_percentage.toFixed(1) + "%";

  makeChart("industryChart", "industryChart", {
    type: "doughnut",
    data: {
      labels: overview.industry_distribution.map((item) => item.label),
      datasets: [{
        label: "Jobs",
        data: overview.industry_distribution.map((item) => item.value),
        backgroundColor: [
          "#0ea5e9", "#22c55e", "#f97316", "#eab308", "#14b8a6",
          "#ef4444", "#6366f1", "#84cc16", "#06b6d4", "#f59e0b"
        ]
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { position: "bottom" } }
    }
  });
}

async function loadSkills() {
  const payload = await fetchJson("/api/skills?top_n=15");

  makeChart("skillsChart", "skillsChart", {
    type: "bar",
    data: {
      labels: payload.items.map((item) => item.label),
      datasets: [{
        label: "Demand Count",
        data: payload.items.map((item) => item.value),
        backgroundColor: "rgba(15, 118, 110, 0.8)",
        borderColor: "#0f766e",
        borderWidth: 1
      }]
    },
    options: {
      indexAxis: "y",
      responsive: true,
      plugins: { legend: { display: false } }
    }
  });
}

async function loadRoles() {
  const payload = await fetchJson("/api/roles?top_n=12");

  makeChart("rolesChart", "rolesChart", {
    type: "bar",
    data: {
      labels: payload.items.map((item) => item.label),
      datasets: [{
        label: "Number of Postings",
        data: payload.items.map((item) => item.value),
        backgroundColor: "rgba(249, 115, 22, 0.8)",
        borderColor: "#f97316",
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } }
    }
  });
}

async function loadSalaryInsights() {
  const payload = await fetchJson("/api/salary-insights");

  makeChart("salaryHistogram", "salaryHistogram", {
    type: "bar",
    data: {
      labels: payload.histogram.bins.map((v) => "$" + fmtNumber(Math.round(v))),
      datasets: [{
        label: "Job Count",
        data: payload.histogram.counts,
        backgroundColor: "rgba(14, 165, 233, 0.75)",
        borderColor: "#0ea5e9",
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      scales: {
        x: { ticks: { maxRotation: 65, minRotation: 65 } }
      }
    }
  });

  makeChart("salaryScatter", "salaryScatter", {
    type: "scatter",
    data: {
      datasets: [{
        label: "Jobs",
        data: payload.scatter.points,
        backgroundColor: "rgba(34, 197, 94, 0.45)",
        pointRadius: 4
      }]
    },
    options: {
      responsive: true,
      scales: {
        x: { title: { display: true, text: "Years of Experience" } },
        y: { title: { display: true, text: "Salary (USD)" } }
      }
    }
  });

  makeChart("industrySalaryChart", "industrySalaryChart", {
    type: "bar",
    data: {
      labels: payload.salary_by_industry.labels,
      datasets: [{
        label: "Median Salary (USD)",
        data: payload.salary_by_industry.values,
        backgroundColor: "rgba(99, 102, 241, 0.75)",
        borderColor: "#6366f1",
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } }
    }
  });
}

function setupPredictionForm() {
  const form = document.getElementById("predictionForm");
  const resultCard = document.getElementById("predictionResult");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const payload = {
      years_experience: parseFloat(document.getElementById("yearsExperience").value),
      skill_count: parseInt(document.getElementById("skillCount").value, 10),
      remote_ratio: parseFloat(document.getElementById("remoteRatio").value),
      company_size: document.getElementById("companySize").value
    };

    try {
      const result = await fetchJson("/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      resultCard.innerHTML = `
        <h3>Prediction Result</h3>
        <p><strong>Category:</strong> ${result.label}</p>
        <p><strong>Probability of High Salary:</strong> ${(result.probability_high_salary * 100).toFixed(2)}%</p>
      `;
    } catch (err) {
      resultCard.innerHTML = `<h3>Prediction Result</h3><p class="error">${err.message}</p>`;
    }
  });
}

function setupRecommendationForm() {
  const form = document.getElementById("skillRecForm");
  const list = document.getElementById("recommendationList");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const rawSkills = document.getElementById("userSkills").value;

    try {
      const payload = await fetchJson("/api/recommend-skills", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ skills: rawSkills })
      });

      list.innerHTML = "";
      if (!payload.recommendations.length) {
        list.innerHTML = "<li>No recommendations found. Try adding more baseline skills.</li>";
        return;
      }

      payload.recommendations.forEach((item) => {
        const li = document.createElement("li");
        li.textContent = `${item.label} (${item.value})`;
        list.appendChild(li);
      });
    } catch (err) {
      list.innerHTML = `<li class="error">${err.message}</li>`;
    }
  });
}

async function initApp() {
  setupNavigation();
  setupPredictionForm();
  setupRecommendationForm();

  await Promise.all([
    loadOverview(),
    loadSkills(),
    loadRoles(),
    loadSalaryInsights()
  ]);
}

initApp().catch((err) => {
  console.error(err);
  alert("Failed to load dashboard data. Check server logs.");
});
