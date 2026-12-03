// Show / hide a password field with the eye button next to it.
document.querySelectorAll('.password-toggle').forEach(function (button) {
  var input = document.getElementById(button.getAttribute('aria-controls'));
  function set(visible) {
    input.type = visible ? 'text' : 'password';
    button.setAttribute('aria-pressed', String(visible));
  }
  button.addEventListener('click', function () { set(input.type === 'password'); });
  // Submit as a password field so the browser does not remember it as ordinary text.
  input.form.addEventListener('submit', function () { set(false); });
});
