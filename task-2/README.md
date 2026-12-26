# Task 2: Semantic HTML portfolio page

A single-page portfolio for Meet Dave, told as a 3D pop-up book. The page itself is semantic HTML5 and CSS.
Open `index.html` in any browser. Nothing to install, and it works offline.

## The idea

I read novels and have written books, so my portfolio is a book. Scrolling opens the cover and turns the pages, and each
page folds up into a paper scene: my study, a tree of skills, one scene per project, my college and a letterbox.

## Requirements

| Requirement | Where |
| --- | --- |
| `header`, `nav`, `main`, `section`, `article`, `footer` | Page landmarks; one `article` per project and education entry |
| About, Skills, Projects, Education, Contact | Five labelled `section` elements |
| Contact form | Labelled, required name, email and message fields |
| Headings | One `h1`, an `h2` per section, `h3` inside sections |
| Alt text | Every picture describes its scene |
| Valid HTML | No errors in the Nu Html Checker, the engine behind the W3C validator |

Tick **X-ray the HTML** in the corner to see every semantic tag labelled on the page. It is a checkbox and CSS `:has()`.

The form uses `mailto:`, so sending opens the visitor's email app. A static page has no server to receive messages.

## The 3D book

The book and its paper pieces were modelled in Blender with a Python script and are drawn by three.js. Each piece is cut
at the spine and glued to both pages, so it folds shut and stands up as the page turns.

The 3D is an extra on top of the HTML. If JavaScript or WebGL is missing, or the visitor prefers reduced motion, the page
shows a picture of each scene instead and stays complete.

## Files

- `index.html`, `style.css`: the page
- `assets/`: portrait, scene pictures and fonts (Shrikhand and Rasa, SIL Open Font License)
- `assets/3d/scene.js`: the built 3D book, with its models inside (includes three.js and meshoptimizer, MIT License)
- `3d-source/`: Blender files, the script that builds the book (`book.py`) and the readable `scene.src.js`
