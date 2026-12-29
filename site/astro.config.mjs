import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

export default defineConfig({
  site: process.env.SITE_URL || 'https://moderndataengineer.uk',
  base: process.env.SITE_BASE || '/',
  integrations: [
    starlight({
      title: 'Modern Data Engineer',
      description: 'Cognitive-science-structured text-first reference, runnable labs, and spaced-repetition prep for Data Engineering & Lakehouse Architecture.',
      customCss: ['./src/styles/cognitive.css'],
      pagefind: true,
      social: [
        { icon: 'github', label: 'GitHub', href: 'https://github.com/santoshjammi29/data-engineering-handbook' },
      ],
      editLink: {
        baseUrl: 'https://github.com/santoshjammi29/data-engineering-handbook/edit/main/',
      },
      sidebar: [
        { label: 'Start Here', link: '/' },
        {
          label: '1 · Learn',
          collapsed: false,
          items: [{ autogenerate: { directory: 'learn' } }],
        },
        {
          label: '2 · Practice',
          collapsed: true,
          items: [{ autogenerate: { directory: 'practice' } }],
        },
        {
          label: '3 · Architecture',
          collapsed: true,
          items: [{ autogenerate: { directory: 'architecture' } }],
        },
        {
          label: '4 · Reference',
          collapsed: true,
          items: [{ autogenerate: { directory: 'reference' } }],
        },
        {
          label: '5 · Interviews',
          collapsed: true,
          items: [{ autogenerate: { directory: 'interviews' } }],
        },
        { label: 'Review Queue', link: '/review/' },
      ],
      head: [
        {
          tag: 'meta',
          attrs: {
            name: 'color-scheme',
            content: 'light dark',
          },
        },
      ],
    }),
  ],
});
