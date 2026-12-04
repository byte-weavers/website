(() => {
  const form = document.getElementById("bw-contact");
  if (!form) return;
  const status = document.getElementById("form-status"), button = form.querySelector("button");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!form.reportValidity()) return;
    button.disabled = true;
    status.textContent = "Sending your enquiry…";
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 20000);
    try {
      const response = await fetch(form.action, {method:"POST",body:new URLSearchParams(new FormData(form)),signal:controller.signal,redirect:"follow"});
      if (!response.ok) throw new Error("HTTP error");
      const result = await response.json();
      if (result.ok !== true) {
        status.textContent = "The service did not accept this enquiry. Please check your information or email us directly.";
        return;
      }
      form.reset();
      status.textContent = "Thank you. Your enquiry has been received.";
    } catch (_) {
      status.textContent = "We could not confirm receipt. Your enquiry may have been received; please contact us by email before retrying.";
    } finally {
      clearTimeout(timer);
      button.disabled = false;
    }
  });
})();