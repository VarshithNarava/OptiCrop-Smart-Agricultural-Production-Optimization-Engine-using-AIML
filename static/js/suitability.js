document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('suitability-form');
  if (!form) return;

  const resultsPanel = document.getElementById('suitability-results');
  const loading = document.getElementById('suitability-loading');
  const empty = document.getElementById('suitability-empty');
  const summary = document.getElementById('suitability-summary');
  const breakdown = document.getElementById('parameter-breakdown');
  const insights = document.getElementById('suitability-insights');
  const btn = document.getElementById('suitability-btn');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form));

    resultsPanel.classList.remove('hidden');
    empty.classList.add('hidden');
    summary.innerHTML = '';
    breakdown.innerHTML = '';
    insights.innerHTML = '';
    loading.classList.remove('hidden');
    btn.disabled = true;

    try {
      const res = await fetch('/api/suitability', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      const result = await res.json();
      loading.classList.add('hidden');

      if (result.success) {
        const scoreClass = result.combined_score >= 80 ? 'high' : result.combined_score >= 65 ? 'medium' : 'low';
        summary.innerHTML = `
          <div class="suitability-header">
            <h3>${result.crop.charAt(0).toUpperCase() + result.crop.slice(1)}</h3>
            <span class="suitability-badge ${scoreClass}">${result.suitability}</span>
          </div>
          <div class="score-grid">
            <div class="score-item"><span class="score-val">${result.combined_score}%</span><span class="score-lbl">Overall Score</span></div>
            <div class="score-item"><span class="score-val">${result.environmental_score}%</span><span class="score-lbl">Environmental Fit</span></div>
            <div class="score-item"><span class="score-val">${result.ml_confidence}%</span><span class="score-lbl">ML Confidence</span></div>
          </div>
          <p class="productivity"><strong>Productivity:</strong> ${result.productivity_potential}</p>
        `;

        const params = result.parameter_scores;
        breakdown.innerHTML = `
          <h3>Parameter Analysis</h3>
          <div class="param-table">
            ${Object.entries(params).map(([key, p]) => `
              <div class="param-row status-${p.status}">
                <span class="param-name">${key.toUpperCase()}</span>
                <span class="param-value">${p.value}</span>
                <span class="param-range">Ideal: ${p.optimal_range}</span>
                <span class="param-score">${p.score}%</span>
                <span class="param-status">${p.status}</span>
              </div>
            `).join('')}
          </div>
        `;

        insights.innerHTML = `
          <h3>Insights</h3>
          <ul class="insights-list">
            ${result.insights.map(i => `<li>${i}</li>`).join('')}
          </ul>
          <p class="sample-note">Based on ${result.sample_count} historical samples for this crop.</p>
        `;
      } else {
        summary.innerHTML = `<p class="error">${result.error}</p>`;
      }
    } catch {
      loading.classList.add('hidden');
      summary.innerHTML = '<p class="error">Request failed. Please try again.</p>';
    } finally {
      btn.disabled = false;
    }
  });
});
