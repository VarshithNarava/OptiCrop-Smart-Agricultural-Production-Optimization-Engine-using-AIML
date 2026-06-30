document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('recommend-form');
  if (!form) return;

  const resultsPanel = document.getElementById('recommend-results');
  const loading = document.getElementById('recommend-loading');
  const empty = document.getElementById('recommend-empty');
  const primary = document.getElementById('primary-result');
  const topCrops = document.getElementById('top-crops');
  const btn = document.getElementById('recommend-btn');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form));

    resultsPanel.classList.remove('hidden');
    empty.classList.add('hidden');
    primary.classList.add('hidden');
    topCrops.classList.add('hidden');
    loading.classList.remove('hidden');
    btn.disabled = true;

    try {
      const res = await fetch('/api/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      const result = await res.json();
      loading.classList.add('hidden');

      if (result.success) {
        primary.classList.remove('hidden');
        topCrops.classList.remove('hidden');
        primary.innerHTML = `
          <div class="crop-badge">${result.recommended_crop}</div>
          <p class="confidence">Confidence: <strong>${result.confidence}%</strong></p>
          <p class="result-desc">Based on your soil NPK, climate, and rainfall data, this crop offers the best yield potential.</p>
        `;
        topCrops.innerHTML = `
          <h3>Top Alternative Crops</h3>
          ${result.top_crops.map((c, i) => `
            <div class="crop-rank-item">
              <span class="rank">#${i + 1}</span>
              <span class="crop-name">${c.crop}</span>
              <div class="progress-bar"><div class="progress-fill" style="width: ${c.confidence}%"></div></div>
              <span class="pct">${c.confidence}%</span>
            </div>
          `).join('')}
        `;
      } else {
        primary.classList.remove('hidden');
        primary.innerHTML = `<p class="error">${result.error}</p>`;
      }
    } catch {
      loading.classList.add('hidden');
      primary.classList.remove('hidden');
      primary.innerHTML = '<p class="error">Request failed. Please try again.</p>';
    } finally {
      btn.disabled = false;
    }
  });
});
