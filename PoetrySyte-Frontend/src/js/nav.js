import { clearAuth, getToken, getUser } from './api.js';

const currentPage = window.location.pathname.split('/').pop() || 'index.html';

document.querySelectorAll('.header__link').forEach((link) => {
  if (link.getAttribute('href') === currentPage) {
    link.classList.add('header__link--active');
  }
});

const loginButton = document.querySelector('.header__login-btn');
if (loginButton && getToken()) {
  const user = getUser();
  loginButton.textContent = user?.name || 'Профиль';
  loginButton.setAttribute('href', 'profile-user.html');
}

const searchForm = document.querySelector('.header__search-form');
const searchInput = document.querySelector('.header__search-input');
if (searchForm) {
  searchForm.addEventListener('submit', (event) => {
    event.preventDefault();
    const query = searchInput?.value.trim();
    if (!query) return;
    window.location.href = `poetry.html?search=${encodeURIComponent(query)}`;
  });
}

window.addEventListener('storage', (event) => {
  if (event.key === 'poetry_token' && !event.newValue) {
    clearAuth();
  }
});
