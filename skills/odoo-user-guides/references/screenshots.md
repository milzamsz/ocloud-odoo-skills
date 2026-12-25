# Screenshots

## Database

Use one of these, in this order:

1. A throwaway database with made-up data, filled through the real screens and imports. Best when records hold personal data.
2. A neutralized copy of production, with documents made for a sample customer. Needed when the customer's own settings and products must be visible.

Capturing presses real buttons, so the copy must be proven isolated first. The neutralization banner alone is not proof. Check outgoing and incoming mail servers, scheduled jobs, payment and delivery providers, messaging, webhooks and the keys of every custom integration, and record the result. The script also stops when the banner is missing. If one point cannot be proven, use sample data or stop.

Run the code version that matches the database. Bind a local server to `127.0.0.1` and stop it afterwards.

## Script, not hand work

Keep a script with one entry per image, so that images can be taken again after an upgrade. Each entry opens the screen, waits for the element it needs, and names what to mark.

- Find elements by field name, action and visible button text. Read the names from the screen or the view first; guessing them costs more runs.
- Wait for the element itself, not for a fixed time only. Maps, popups and editors open late.
- Fail when a marked element is missing. A silent miss gives a picture with a wrong or missing number.
- Write to a temporary folder first, look at all images, then replace.
- Refuse a page whose text matches the pattern of a real identity or phone number.

## Numbers

- A number on the image is the step number in the article that shows it. Change both together.
- Two articles with different steps need two images, even of the same screen.
- Use one strong color with enough contrast for all marks, such as white on dark red, and nothing else on the page in that style.
- Hide banners before measuring positions: they move the page.
- Skip numbers on pictures that only show a result or a list.

## Open large on click

A full ERP screen is too small to read in an article column, and worse on a phone. Every picture in an article opens large in a modal:

- Use the native `<dialog>` with `showModal()`. It brings Esc, the focus trap and the return of focus; no library is needed.
- Put each picture in a real button named after its alt text, so that the keyboard and a screen reader can open it. Without JavaScript the picture stays as it is.
- Close with a visible × button, Esc, and a click beside the picture. Show the alt text as caption.
- On a phone do not fit the picture to the screen: that is as small as in the article. Show it at a readable width, about 60rem, and let it scroll inside the modal.
- Keep the content security policy of the site: a bundled script, no inline handlers.
- Test it in a browser: opens larger than in the article, all three ways to close, focus returns, no accessibility violations, and nothing wider than the phone screen.

## Look at each image

Check for: a mark on the wrong button (two widgets can share a field name), covered text, real data, an open tooltip, and names or icons that differ from the article. The last one is often an error in the text, for example "gear icon" where the theme shows three dots.
