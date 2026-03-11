// static/script.js
// Small client-side helpers (kept minimal; quiz logic & score handled on server)

// Example: prevent accidental resubmit on refresh by disabling submit button after click
document.addEventListener('submit', function (e) {
  const form = e.target;
  if (form.tagName.toLowerCase() === 'form') {
    const submit = form.querySelector('button[type="submit"], input[type="submit"]');
    if (submit) {
      submit.disabled = true;
      submit.innerText = 'Submitting...';
    }
  }
});
