
const API_BASE = 'http://localhost:5000/api';

function updateSlider(input, spanId, unit) {
  document.getElementById(spanId).textContent = input.value;
  updateProgress();
}

function selectOption(groupId, val, btn) {
  document.getElementById(groupId).dataset.value = val;
  btn.closest('.btn-group').querySelectorAll('.opt-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  updateProgress();
}

function updateProgress() {
  const total = 8;
  const bar = document.getElementById('progressBar');
  const label = document.getElementById('progressLabel');
  // Count interacted: all sliders are always "answered" since they have defaults
  bar.style.setProperty('--prog', '100%');
  label.textContent = total + ' / ' + total;
}

async function analyze() {
  const payload = {
    sleep_hours: parseFloat(document.getElementById('sleep_hours').value),
    heart_rate: parseInt(document.getElementById('heart_rate').value),
    study_hours: parseFloat(document.getElementById('study_hours').value),
    caffeine_cups: parseInt(document.getElementById('caffeine_cups').dataset.value || 1),
    appetite_loss: parseInt(document.getElementById('appetite_loss').value),
    concentration: parseInt(document.getElementById('concentration').value),
    physical_symptoms: parseInt(document.getElementById('physical_symptoms').value),
    negative_thoughts: parseInt(document.getElementById('negative_thoughts').value)
  };

  document.getElementById('loadingOverlay').classList.remove('hidden');

  try {
    const resp = await fetch(API_BASE + '/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || 'API error');
    showResults(data);
  } catch (err) {
    document.getElementById('loadingOverlay').classList.add('hidden');
    alert('Error: ' + err.message + '\n\nMake sure the backend server is running on port 5000.');
  }
}

function showResults(data) {
  document.getElementById('loadingOverlay').classList.add('hidden');
  document.getElementById('form').classList.add('hidden');
  document.getElementById('results').classList.remove('hidden');
  document.getElementById('results').scrollIntoView({ behavior: 'smooth' });

  // Timestamp
  const d = new Date(data.timestamp);
  document.getElementById('resultTime').textContent = d.toLocaleString();

  // Score ring animation
  const ring = document.getElementById('ringFill');
  const circumference = 2 * Math.PI * 80;
  ring.style.stroke = data.color;
  setTimeout(() => {
    const offset = circumference - (data.score / 100) * circumference;
    ring.style.strokeDashoffset = offset;
  }, 200);

  // Score number count-up
  let current = 0;
  const target = data.score;
  const step = target / 60;
  const counter = setInterval(() => {
    current = Math.min(current + step, target);
    document.getElementById('scoreNum').textContent = Math.round(current);
    if (current >= target) clearInterval(counter);
  }, 16);

  // Level
  const levelEl = document.getElementById('scoreLevel');
  levelEl.textContent = data.level;
  levelEl.style.color = data.color;

  // Message
  document.getElementById('resultMsg').textContent = data.message;

  // Breakdown bars
  const labelMap = {
    sleep_hours: 'Sleep Quality',
    heart_rate: 'Heart Rate',
    study_hours: 'Study Hours',
    caffeine_cups: 'Caffeine Intake',
    appetite_loss: 'Appetite Loss',
    concentration: 'Concentration Difficulty',
    physical_symptoms: 'Physical Symptoms',
    negative_thoughts: 'Negative Thoughts'
  };
  const colorMap = { Low: '#22c55e', Moderate: '#f59e0b', High: '#f97316', Severe: '#ef4444' };

  const barsEl = document.getElementById('breakdownBars');
  barsEl.innerHTML = '';
  Object.entries(data.breakdown).forEach(([key, val]) => {
    let barColor = val < 30 ? '#22c55e' : val < 60 ? '#f59e0b' : '#ef4444';
    const row = document.createElement('div');
    row.className = 'bar-row';
    row.innerHTML = `
      <div class="bar-label">${labelMap[key] || key}</div>
      <div class="bar-track"><div class="bar-fill" style="width:0%;background:${barColor}" data-target="${val}"></div></div>
      <div class="bar-val">${val}</div>`;
    barsEl.appendChild(row);
  });
  setTimeout(() => {
    barsEl.querySelectorAll('.bar-fill').forEach(el => {
      el.style.width = el.dataset.target + '%';
    });
  }, 300);

  // Recommendations
  const recsEl = document.getElementById('recsGrid');
  recsEl.innerHTML = data.recommendations.map(r => `
    <div class="rec-card">
      <div class="rec-icon">${r.icon}</div>
      <div class="rec-title">${r.title}</div>
      <div class="rec-text">${r.text}</div>
    </div>`).join('');
}

function retake() {
  document.getElementById('results').classList.add('hidden');
  document.getElementById('form').classList.remove('hidden');
  document.getElementById('form').scrollIntoView({ behavior: 'smooth' });
}

// Init progress on load
window.addEventListener('DOMContentLoaded', updateProgress);
