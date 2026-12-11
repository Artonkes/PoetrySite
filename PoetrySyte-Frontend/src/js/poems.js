import '../scss/main.scss';
import '../scss/poems.scss';
import './stars.js';
import './nav.js';
import { apiFetch, escapeHtml, formatDate, getToken, parseDate, showMessage } from './api.js';

const feedList = document.getElementById('feed-list');
const feedMessage = document.getElementById('feed-message');
const searchInput = document.querySelector('.header__search-input');

let currentPoems = [];

function renderCard(poem) {
  const score = Number(poem.rating_score ?? 0);
  const userRating = Number(poem.user_rating ?? 0);
  const upActive = userRating === 1;
  const downActive = userRating === -1;

  return `
    <article class="poem-card" data-id="${poem.id}" data-user-rating="${userRating}">
      <div class="poem-card__votes">
        <button class="poem-card__vote-btn poem-card__vote-btn--up ${upActive ? 'is-active' : ''}" type="button" aria-label="Голос вверх" aria-pressed="${upActive}" data-vote="1">▲</button>
        <span class="poem-card__vote-count">${score}</span>
        <button class="poem-card__vote-btn poem-card__vote-btn--down ${downActive ? 'is-active' : ''}" type="button" aria-label="Голос вниз" aria-pressed="${downActive}" data-vote="-1">▼</button>
      </div>

      <div class="poem-card__body">
        <p class="poem-card__meta">
          <span class="poem-card__author">u/${escapeHtml(poem.author_name)}</span>
          <span class="poem-card__time">${escapeHtml(formatDate(poem.create_at))}</span>
        </p>
        <h2 class="poem-card__title">
          <a class="poem-card__link" href="poetry.html?id=${poem.id}">${escapeHtml(poem.name)}</a>
        </h2>
        <p class="poem-card__genre">Жанр: ${escapeHtml(poem.genre)}</p>
        <p class="poem-card__text">${escapeHtml(poem.text)}</p>
      </div>
    </article>
  `;
}

function renderPoems(poems) {
  if (!feedList) return;

  if (!poems.length) {
    feedList.innerHTML = '';
    showMessage(feedMessage, 'Стихов пока нет');
    return;
  }

  showMessage(feedMessage, '');
  feedList.innerHTML = poems.map(renderCard).join('');
}

function sortNewestFirst(poems) {
  return [...poems].sort((a, b) => {
    const dateA = parseDate(a.create_at)?.getTime() ?? 0;
    const dateB = parseDate(b.create_at)?.getTime() ?? 0;
    return dateB - dateA;
  });
}

function renderWithSort() {
  renderPoems(sortNewestFirst(currentPoems));
}

async function loadFeed() {
  try {
    showMessage(feedMessage, 'Загрузка...', 'ok');
    const poems = await apiFetch('/api/poetry/v1/feed_poetry/');
    currentPoems = Array.isArray(poems) ? poems : [];
    renderWithSort();
  } catch (error) {
    showMessage(feedMessage, error.message);
  }
}

function updateCardRating(card, rating) {
  if (!card) return;

  const score = Number(rating.score ?? 0);
  const userRating = Number(rating.user_rating ?? 0);

  card.dataset.userRating = String(userRating);

  const count = card.querySelector('.poem-card__vote-count');
  if (count) count.textContent = String(score);

  card.querySelectorAll('[data-vote]').forEach((button) => {
    const active = Number(button.dataset.vote) === userRating;
    button.classList.toggle('is-active', active);
    button.setAttribute('aria-pressed', String(active));
  });
}

async function handleVoteClick(event) {
  const button = event.target.closest('[data-vote]');
  if (!button || !feedList?.contains(button)) return;

  const card = button.closest('.poem-card');
  if (!card) return;

  const poemId = Number(card.dataset.id);
  const value = Number(button.dataset.vote);
  const currentRating = Number(card.dataset.userRating ?? 0);

  if (!getToken()) {
    showMessage(feedMessage, 'Войдите в аккаунт, чтобы оценивать стихи');
    return;
  }

  button.disabled = true;

  try {
    const result = value === currentRating
      ? await apiFetch(`/api/poetry/v1/rate/${poemId}/`, { method: 'DELETE' })
      : await apiFetch(`/api/poetry/v1/rate/${poemId}/`, { method: 'POST', body: { value } });

    updateCardRating(card, result);

    const poem = currentPoems.find((item) => item.id === poemId);
    if (poem) {
      poem.rating_score = result.score;
      poem.rating_count = result.count;
      poem.user_rating = result.user_rating;
    }

    showMessage(feedMessage, '');
  } catch (error) {
    showMessage(feedMessage, error.message);
  } finally {
    button.disabled = false;
  }
}

async function loadDetail(poetryId) {
  try {
    showMessage(feedMessage, 'Загрузка...', 'ok');
    const poem = await apiFetch(`/api/poetry/v1/get/${poetryId}/`);

    currentPoems = [{ ...poem, author_name: poem.author_name || `id ${poem.author_id}` }];
    renderPoems(currentPoems);
  } catch (error) {
    showMessage(feedMessage, error.message);
  }
}

async function searchPoems(query) {
  try {
    showMessage(feedMessage, 'Поиск...', 'ok');
    const poems = await apiFetch(`/api/poetry/v1/search_poetry/${encodeURIComponent(query)}`);
    currentPoems = Array.isArray(poems) ? poems : [];
    renderWithSort();
  } catch (error) {
    showMessage(feedMessage, error.message);
  }
}

function initFeedPage() {
  if (!feedList) return;

  feedList.addEventListener('click', handleVoteClick);

  const params = new URLSearchParams(window.location.search);
  const poetryId = params.get('id');
  const query = params.get('search');

  if (searchInput && query) searchInput.value = query;

  if (poetryId) {
    loadDetail(poetryId);
  } else if (query) {
    searchPoems(query);
  } else {
    loadFeed();
  }
}

// ===== Страница создания стиха =====
function initCreatePage() {
  const createForm = document.getElementById('create-poem-form');
  if (!createForm) return;

  const message = document.getElementById('create-message');

  if (!getToken()) {
    showMessage(message, 'Чтобы создать стих, войдите в аккаунт');
  }

  createForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    showMessage(message, '');

    if (!getToken()) {
      showMessage(message, 'Чтобы создать стих, войдите в аккаунт');
      window.location.href = 'login.html';
      return;
    }

    const name = document.getElementById('poem-name').value.trim();
    const text = document.getElementById('poem-text').value.trim();
    const genre = document.getElementById('poem-genre').value.trim();

    if (!name || !text || !genre) {
      showMessage(message, 'Заполните название, жанр и текст');
      return;
    }

    const button = createForm.querySelector('button[type="submit"]');
    button.disabled = true;

    try {
      const poem = await apiFetch('/api/poetry/v1/create/', {
        method: 'POST',
        body: { name, text, genre },
      });
      showMessage(message, 'Стих создан, перенаправление...', 'ok');
      window.location.href = `poetry.html?id=${poem.id}`;
    } catch (error) {
      showMessage(message, error.message);
    } finally {
      button.disabled = false;
    }
  });
}

initCreatePage();
initFeedPage();
