// "Add to cart" without reloading the page.
// If anything goes wrong we just submit the form normally, so the site still works.

const toast = document.getElementById("toast");
let toastTimer;

function showToast(text, ok) {
  toast.textContent = text;
  toast.className = "toast " + (ok ? "ok" : "err");
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(function () {
    toast.hidden = true;
  }, 2200);
}

const forms = document.querySelectorAll("form.add-form");

forms.forEach(function (form) {
  form.addEventListener("submit", async function (event) {
    event.preventDefault(); // stop the normal page reload

    try {
      const response = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
      if (!response.ok) {
        throw new Error("Server error");
      }
      const data = await response.json();
      document.getElementById("cart-count").textContent = data.count;
      showToast(data.message, data.ok);
    } catch (error) {
      form.submit();
    }
  });
});
