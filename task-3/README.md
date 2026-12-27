# Day 3: Responsive layout with CSS Flexbox and Grid

The Day 2 portfolio page, styled with its own CSS file, `style.css`. There is no framework and no JavaScript.

| Asked for | Where it is |
| --- | --- |
| Flexbox navigation bar | `nav` and `nav ul` in `style.css` |
| Grid for Skills | `#skills .text`: 1 column on mobile, 2 on tablet and desktop |
| Grid for Projects | `.project-grid`: 1 column on mobile, 2 on tablet, 3 on desktop |
| Media queries | Base styles for mobile (below 600px), then `min-width: 600px` for tablet and `min-width: 1000px` for desktop |
| Colour palette | Six colours saved as variables in `:root` |
| Google Fonts | Shrikhand for headings and Rasa for text, linked in `index.html` |

## Changes to the Day 2 HTML

- Linked the Google Fonts and added my name to the navigation bar
- Wrapped each skill group, and the list of projects, in a `div` so Grid can lay them out
- Left out the 3D book script and the X-ray switch, because this task is only HTML and CSS

## Screenshots

- [Desktop view, 1440px](screenshots/desktop.webp)
- [Mobile view, 390px](screenshots/mobile.jpg)

To view the page, open `index.html` in a browser.
