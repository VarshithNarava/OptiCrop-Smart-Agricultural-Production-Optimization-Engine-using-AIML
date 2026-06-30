document.addEventListener('DOMContentLoaded', () => {
  const search = document.getElementById('crop-search');
  const cards = document.querySelectorAll('.crop-card');
  if (!search || !cards.length) return;

  search.addEventListener('input', () => {
    const query = search.value.trim().toLowerCase();
    cards.forEach((card) => {
      const crop = card.dataset.crop || '';
      card.style.display = crop.includes(query) ? '' : 'none';
    });
  });
});
