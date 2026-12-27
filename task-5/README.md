# Day 5: Tailwind CSS restyle and first deployment

A copy of my portfolio styled with Tailwind CSS instead of my own CSS file, and deployed on GitHub Pages.

**Live link:** https://meetdave-25.github.io/fullstack-internship-MeetDave/task-5/

| Asked for | Where it is |
| --- | --- |
| Styled with Tailwind CSS | Utility classes in `index.html`. The Day 4 `style.css` is not used |
| Tailwind CLI | `npm run build` reads `src/input.css` and writes `output.css` |
| Own colours and fonts | `@theme` in `src/input.css`, used as classes like `bg-gold` and `font-display` |
| Responsive with Tailwind breakpoints | Base classes for mobile, `sm:` from 640px, `md:` from 768px and `lg:` from 1024px |
| Projects grid | `grid-cols-1 sm:grid-cols-2 lg:grid-cols-3` |
| Dark theme | `dark:` classes, switched by the button in the navigation bar |
| Free deployment | GitHub Pages, from the `main` branch |

The mobile menu, theme switch and form checks from Day 4 are in `script.js`.

## Screenshots

- [Desktop, 1440px](screenshots/desktop.webp)
- [Tablet, 768px](screenshots/tablet.webp)
- [Mobile, 390px](screenshots/mobile.webp)
- [Dark theme](screenshots/dark.webp)

## Run it

Open `index.html` in a browser. `output.css` is already built, so nothing needs installing.

To change the styles:

```
npm install
npm run dev
```
