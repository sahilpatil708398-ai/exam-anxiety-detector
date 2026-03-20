const API_BASE = "http://localhost:5000/api";

// Fetch and display total assessment count on home page
async function loadStats() {
  const el = document.getElementById("total-count");
  if (!el) return;
  try {
    const res = await fetch(`${API_BASE}/stats`);
    const data = await res.json();
    el.textContent = data.total_assessments ?? 0;
  } catch {
    el.textContent = "—";
  }
}

loadStats();
