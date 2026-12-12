import { apiFetch, setAuth, showMessage } from './api.js';

const loginForm = document.getElementById('login-form');
const registerForm = document.getElementById('register-form');

function getPasswordIssues(password) {
  const issues = [];
  if (password.length < 6) issues.push('минимум 6 символов');
  if (!/[A-ZА-ЯЁ]/.test(password)) issues.push('заглавную букву');
  if (!/[a-zа-яё]/.test(password)) issues.push('строчную букву');
  if (!/\d/.test(password)) issues.push('цифру');
  if (!/[^a-zA-Zа-яА-ЯёЁ0-9\s]/.test(password)) issues.push('спецсимвол');
  return issues;
}

function showPasswordIssues(message, issues) {
  if (!issues.length) {
    showMessage(message, '');
    return;
  }
  showMessage(message, `В пароле не хватает: ${issues.join(', ')}`);
}

if (loginForm) {
  const message = document.getElementById('login-message');

  loginForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    showMessage(message, '');

    const name = document.getElementById('login-name').value.trim();
    const password = document.getElementById('login-password').value;

    if (!name || !password) {
      showMessage(message, 'Введите логин и пароль');
      return;
    }

    const button = loginForm.querySelector('button[type="submit"]');
    button.disabled = true;

    try {
      const data = await apiFetch('/api/users/v1/authorization', {
        method: 'POST',
        auth: false,
        body: { name, password },
      });

      setAuth(data.access_token, { id: data.user_id, name: data.name });
      showMessage(message, 'Успешный вход, перенаправление...', 'ok');
      window.location.href = 'profile-user.html';
    } catch (error) {
      showMessage(message, error.message);
    } finally {
      button.disabled = false;
    }
  });
}

if (registerForm) {
  const message = document.getElementById('register-message');
  const passwordInput = document.getElementById('register-password');

  passwordInput?.addEventListener('input', () => {
    if (!passwordInput.value) {
      showMessage(message, '');
      return;
    }
    showPasswordIssues(message, getPasswordIssues(passwordInput.value));
  });

  registerForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    showMessage(message, '');

    const name = document.getElementById('register-name').value.trim();
    const password = passwordInput?.value ?? '';
    const issues = getPasswordIssues(password);

    if (!name || !password) {
      showMessage(message, 'Введите логин и пароль');
      return;
    }

    if (issues.length) {
      showPasswordIssues(message, issues);
      return;
    }

    const button = registerForm.querySelector('button[type="submit"]');
    button.disabled = true;

    try {
      await apiFetch('/api/users/v1/registration/', {
        method: 'POST',
        auth: false,
        body: { name, password },
      });

      const data = await apiFetch('/api/users/v1/authorization', {
        method: 'POST',
        auth: false,
        body: { name, password },
      });

      setAuth(data.access_token, { id: data.user_id, name: data.name });
      showMessage(message, 'Аккаунт создан, перенаправление...', 'ok');
      window.location.href = 'profile-user.html';
    } catch (error) {
      showMessage(message, error.message);
    } finally {
      button.disabled = false;
    }
  });
}
