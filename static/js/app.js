const toggle = document.querySelector(".nav-toggle");
const menu = document.querySelector("#nav-menu");
if (toggle && menu) {
  toggle.addEventListener("click", () => {
    const isOpen = menu.classList.toggle("open");
    toggle.setAttribute("aria-expanded", String(isOpen));
  });
}

document.querySelectorAll(".toast").forEach((toast) => {
  toast.addEventListener("click", () => toast.remove());
  setTimeout(() => toast.remove(), 5500);
});

if (typeof Chart !== "undefined") {
  const subjectCanvas = document.getElementById("subjectChart");
  if (subjectCanvas && window.EDUPULSE_SUBJECTS && window.EDUPULSE_SUBJECTS.labels.length) {
    new Chart(subjectCanvas, {
      type: "bar",
      data: {
        labels: window.EDUPULSE_SUBJECTS.labels,
        datasets: [
          {
            label: "Average (%)",
            data: window.EDUPULSE_SUBJECTS.scores,
            backgroundColor: "rgba(15, 118, 110, 0.85)",
            borderRadius: 6,
          },
          {
            label: "Target (%)",
            data: window.EDUPULSE_SUBJECTS.targets,
            backgroundColor: "rgba(148, 163, 184, 0.45)",
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: { y: { beginAtZero: true, max: 100 } },
        plugins: { legend: { position: "bottom" } },
      },
    });
  }

  const trendCanvas = document.getElementById("trendChart");
  if (trendCanvas && window.EDUPULSE_TREND && window.EDUPULSE_TREND.labels.length) {
    new Chart(trendCanvas, {
      type: "line",
      data: {
        labels: window.EDUPULSE_TREND.labels,
        datasets: [
          {
            label: "Average Score (%)",
            data: window.EDUPULSE_TREND.scores,
            borderColor: "#0f766e",
            backgroundColor: "rgba(15, 118, 110, 0.14)",
            fill: true,
            tension: 0.35,
            pointRadius: 4,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: { y: { beginAtZero: true, max: 100 } },
        plugins: { legend: { position: "bottom" } },
      },
    });
  }
}
