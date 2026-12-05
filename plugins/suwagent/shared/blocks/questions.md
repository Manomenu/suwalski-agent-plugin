# Open questions

What waits on the owner's decision, as one form in one section near the end. Each question says why
it matters and marks the recommended option. The page adds a free-text box to each question, and
the answers go into the feedback the owner copies for the agent.

```html
<form class="questions">
  <fieldset data-id="q1">
    <legend>Jaki separator w CSV?</legend>
    <p class="why">Polski Excel oczekuje średnika, narzędzia BI przecinka.</p>
    <label data-recommended><input type="radio" value="semicolon"><span><b>Średnik</b><small>działa od razu w Excelu PL</small></span></label>
    <label><input type="radio" value="comma"><span><b>Przecinek</b><small>standard RFC 4180</small></span></label>
  </fieldset>
</form>
```

- `radio` for one choice, `checkbox` for several; no options at all is a free-text question.
- Ask only what changes the work; decide the rest and say so. An answer moves into the text, and the
  question leaves the page.
