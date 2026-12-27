# Day 4: JavaScript DOM and form validation

The Day 3 portfolio with JavaScript added in `script.js`. No libraries are used.

![Form validation: empty fields, a wrong email, a short message, then a valid form](screenshots/form-validation.gif)

| Asked for | Where it is in `script.js` |
| --- | --- |
| Mobile menu toggle | `setMenu()`. Below 600px the Menu button opens and closes the links. Choosing a link or pressing Escape also closes it |
| Light and dark theme | `setTheme()` and `saveTheme()`. The choice is saved in `localStorage` as `theme` |
| Required fields | `getError()` checks that name, email and message are not empty |
| Valid email format | `getError()` tests the email against `EMAIL_PATTERN` |
| Message of at least 20 characters | `getError()` counts the characters without spaces at the ends |
| Error under each field | `checkField()` writes into the `span` below that field |
| Sending the form | The `submit` listener stops the browser's own submit. `getMailLink()` then builds an email link with the subject and message filled in, which opens the visitor's email app |
| `addEventListener`, `querySelector`, template literals | Used in all three parts |

If JavaScript is turned off, the links stay visible and the browser's own form checks still work.

To view the page, open `index.html` in a browser.
