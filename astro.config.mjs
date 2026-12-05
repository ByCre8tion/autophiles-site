import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
export default defineConfig({
  site: 'https://autophiles-demo-cre8tive.web.app',
  output: 'static',
  integrations: [react()],
  build: { format: 'file' },
  trailingSlash: 'never',
});
