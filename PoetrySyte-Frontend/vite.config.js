import { defineConfig } from 'vite';
import { resolve } from 'path';
import injectHTML from 'vite-plugin-html-inject';

export default defineConfig({
  plugins: [injectHTML()],
  build: {
    rollupOptions: {
      input: {
        main: resolve(__dirname, 'index.html'),
        about: resolve(__dirname, 'about.html'),
        help: resolve(__dirname, 'help.html'),
        poetry: resolve(__dirname, 'poetry.html'),
        createPoems: resolve(__dirname, 'create-poems.html'),
        login: resolve(__dirname, 'login.html'),
        registration: resolve(__dirname, 'registration.html'),
        profile: resolve(__dirname, 'profile-user.html'),
      },
    },
  },
});
