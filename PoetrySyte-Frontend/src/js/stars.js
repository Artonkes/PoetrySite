function createStars(count = 150) {
  const container = document.getElementById('stars');
  if (!container) return;

  const { innerWidth, innerHeight } = window;

  for (let i = 0; i < count; i++) {
    const star = document.createElement('div');
    star.classList.add('star');

    const x = Math.random() * innerWidth;
    const y = Math.random() * innerHeight;
    const size = 1 + Math.random() * 3;
    const duration = 2 + Math.random() * 3;
    const delay = Math.random() * 5;

    star.style.left = `${x}px`;
    star.style.top = `${y}px`;
    star.style.width = `${size}px`;
    star.style.height = `${size}px`;
    star.style.animationDuration = `${duration}s`;
    star.style.animationDelay = `${delay}s`;

    container.appendChild(star);
  }
}

function resetStars() {
  const container = document.getElementById('stars');
  if (!container) return;

  container.innerHTML = '';
  createStars();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => createStars());
} else {
  createStars();
}

window.addEventListener('resize', resetStars);
