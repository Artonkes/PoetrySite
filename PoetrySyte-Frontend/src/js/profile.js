import '../scss/main.scss';
import '../scss/profile.scss';
import './stars.js';
import './nav.js';
import { apiFetch, clearAuth, escapeHtml, formatDate, getToken, parseDate, showMessage } from './api.js';

const nameEl = document.getElementById('profile-name');
const poetryEl = document.getElementById('profile-poetry');
const dataEl = document.getElementById('profile-data');
const messageEl = document.getElementById('profile-message');

const modal = document.getElementById('delete-modal');
const modalText = document.getElementById('delete-modal-text');
const modalCancel = document.getElementById('delete-modal-cancel');
const modalConfirm = document.getElementById('delete-modal-confirm');

let myPoems = [];
let pendingDeleteId = null;

function renderPoems() {
  if (!poetryEl) return;

  if (!myPoems.length) {
    poetryEl.innerHTML = '<h1>Мои стихи</h1><p>Здесь пока нет стихов</p>';
    return;
  }

  const items = myPoems
    .map(
      (poem) => `
        <div class="profile-poem">
          <div class="profile-poem__info">
            <a class="poem-card__link" href="poetry.html?id=${poem.id}">${escapeHtml(poem.name)}</a>
            <span class="poem-card__time">${escapeHtml(formatDate(poem.create_at))}</span>
          </div>
          <button class="profile-poem__delete" type="button" data-delete-id="${poem.id}" data-delete-name="${escapeHtml(poem.name)}">Удалить</button>
        </div>
      `,
    )
    .join('');

  poetryEl.innerHTML = `<h1>Мои стихи</h1>${items}`;

  poetryEl.querySelectorAll('[data-delete-id]').forEach((button) => {
    button.addEventListener('click', () => {
      pendingDeleteId = Number(button.dataset.deleteId);
      if (modalText) {
        modalText.textContent = `Стих «${button.dataset.deleteName}» будет удалён безвозвратно.`;
      }
      openModal();
    });
  });
}

function openModal() {
  if (!modal) return;
  modal.hidden = false;
  document.body.classList.add('modal-open');
}

function closeModal() {
  if (!modal) return;
  modal.hidden = true;
  pendingDeleteId = null;
  document.body.classList.remove('modal-open');
}

async function deletePoem() {
  if (pendingDeleteId == null) return;

  const id = pendingDeleteId;
  modalConfirm.disabled = true;

  try {
    await apiFetch(`/api/poetry/v1/delete/${id}/`, { method: 'DELETE' });
    myPoems = myPoems.filter((poem) => poem.id !== id);
    closeModal();
    renderPoems();
    showMessage(messageEl, 'Стих удалён', 'ok');
  } catch (error) {
    closeModal();
    showMessage(messageEl, error.message);
  } finally {
    modalConfirm.disabled = false;
  }
}

modalCancel?.addEventListener('click', closeModal);
modalConfirm?.addEventListener('click', deletePoem);
modal?.querySelectorAll('[data-close-modal]').forEach((el) => {
  el.addEventListener('click', closeModal);
});
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && modal && !modal.hidden) closeModal();
});

async function loadProfile() {
  if (!getToken()) {
    showMessage(messageEl, 'Войдите в аккаунт, чтобы открыть профиль');
    window.location.href = 'login.html';
    return;
  }

  try {
    const user = await apiFetch('/api/users/v1/me/');
    if (nameEl) nameEl.textContent = user.name;

    if (dataEl) {
      dataEl.innerHTML = `
        <h1>Data</h1>
        <p>ID: ${escapeHtml(user.id)}</p>
        <p>Имя: ${escapeHtml(user.name)}</p>
        <button type="button" id="logout-btn">Выйти</button>
      `;
      document.getElementById('logout-btn')?.addEventListener('click', () => {
        clearAuth();
        window.location.href = 'index.html';
      });
    }

    try {
      const feed = await apiFetch('/api/poetry/v1/feed_poetry/', { auth: false });
      myPoems = (Array.isArray(feed) ? feed : [])
        .filter((poem) => poem.author_id === user.id)
        .sort((a, b) => {
          const dateA = parseDate(a.create_at)?.getTime() ?? 0;
          const dateB = parseDate(b.create_at)?.getTime() ?? 0;
          return dateB - dateA;
        });
      renderPoems();
    } catch {
      myPoems = [];
      renderPoems();
    }
  } catch (error) {
    showMessage(messageEl, error.message);
    clearAuth();
  }
}

loadProfile();
