document.addEventListener('DOMContentLoaded', () => {
  const tabButtons = document.querySelectorAll('.tab-btn');
  const panels = document.querySelectorAll('.season-panel');

  tabButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const season = btn.dataset.season;
      tabButtons.forEach((b) => b.classList.remove('active'));
      panels.forEach((p) => p.classList.remove('active'));
      btn.classList.add('active');
      document.querySelector(`[data-season-panel="${season}"]`)?.classList.add('active');
    });
  });

  const form = document.getElementById('seasonal-form');
  const resultsPanel = document.getElementById('seasonal-results');
  const loading = document.getElementById('seasonal-loading');
  const empty = document.getElementById('seasonal-empty');
  const output = document.getElementById('seasonal-output');

  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    resultsPanel.classList.remove('hidden');
    empty.classList.add('hidden');
    output.classList.add('hidden');
    loading.classList.remove('hidden');

    const formData = new FormData(form);
    const payload = Object.fromEntries(formData.entries());

    try {
      const res = await fetch('/api/seasonal/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      loading.classList.add('hidden');

      if (!data.success) {
        output.innerHTML = `<div class="error-msg">${data.error || 'Request failed.'}</div>`;
        output.classList.remove('hidden');
        return;
      }

      const seasonName = data.season_info?.name || data.inferred_season;
      const seasonalList = (data.seasonal_top_crops || [])
        .map((c) => `<li><strong>${c.crop}</strong> — ${c.confidence}% confidence</li>`)
        .join('');

      output.innerHTML = `
        <div class="primary-result visible">
          <div class="result-badge">Inferred Season</div>
          <h3>${seasonName}</h3>
          <p>${data.season_info?.description || ''}</p>
          <p class="result-confidence">Best seasonal match: <strong>${data.recommended_crop}</strong> (${data.confidence}%)</p>
        </div>
        <div class="seasonal-lists">
          <div>
            <h4>Top Seasonal Recommendations</h4>
            <ul>${seasonalList || '<li>No seasonal matches — showing ML fallback.</li>'}</ul>
          </div>
          <div>
            <h4>All Crops in ${seasonName}</h4>
            <div class="chip-row">
              ${(data.seasonal_crops || []).map((c) => `<span class="chip">${c}</span>`).join('')}
            </div>
          </div>
        </div>
      `;
      output.classList.remove('hidden');
    } catch {
      loading.classList.add('hidden');
      output.innerHTML = '<div class="error-msg">Network error. Please try again.</div>';
      output.classList.remove('hidden');
    }
  });
});
