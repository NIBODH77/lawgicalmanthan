(function () {
  "use strict";

  function resolveApiBase() {
    if (window.LAWGICAL_API_BASE) {
      return window.LAWGICAL_API_BASE.replace(/\/$/, "");
    }
    if (window.location.protocol === "file:") {
      return "http://127.0.0.1:8000/api";
    }
    var port = window.location.port;
    var host = window.location.hostname;
    if ((host === "localhost" || host === "127.0.0.1") && port && port !== "8000") {
      return "http://127.0.0.1:8000/api";
    }
    return "/api";
  }

  var API_BASE = resolveApiBase();

  function setStatusBox(el, message, isError) {
    if (!el) return;
    el.textContent = message;
    el.style.display = "block";
    el.style.marginTop = "12px";
    el.style.padding = "10px 14px";
    el.style.borderRadius = "4px";
    el.style.fontSize = "13px";
    el.style.fontWeight = "600";
    if (isError) {
      el.style.backgroundColor = "#fdecea";
      el.style.color = "#a92222";
      el.style.border = "1px solid #f5c6cb";
    } else {
      el.style.backgroundColor = "#edf7ed";
      el.style.color = "#1e5e26";
      el.style.border = "1px solid #c3e6cb";
    }
  }

  function bindContactForm() {
    var form = document.getElementById("contact-form");
    if (!form) return;

    var statusEl = document.getElementById("contact-form-status");
    if (!statusEl) {
      statusEl = document.createElement("div");
      statusEl.id = "contact-form-status";
      statusEl.style.display = "none";
      form.appendChild(statusEl);
    }

    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var submitBtn = form.querySelector('button[type="submit"], #submit');
      var originalText = submitBtn ? submitBtn.textContent : "";

      var nameInput = form.querySelector('[name="name"]');
      var emailInput = form.querySelector('[name="email"]');
      var phoneInput = form.querySelector('[name="phone"]');
      var addressInput = form.querySelector('[name="address"]');
      var messageInput = form.querySelector('[name="message"]');

      var payload = {
        name: nameInput ? nameInput.value.trim() : "",
        email: emailInput ? emailInput.value.trim() : "",
        phone: phoneInput ? phoneInput.value.trim() : "",
        address: addressInput ? addressInput.value.trim() || null : null,
        message: messageInput ? messageInput.value.trim() : "",
        source_page: form.getAttribute("data-source") || "contact-us"
      };

      if (!payload.name || !payload.email || !payload.phone || !payload.message) {
        setStatusBox(statusEl, "Please fill in Name, Email, Phone, and Message.", true);
        return;
      }

      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = "Sending...";
      }

      try {
        var res = await fetch(API_BASE + "/inquiries", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });
        var data = await res.json().catch(function () { return {}; });
        if (!res.ok) {
          var errMsg = "Unable to submit your request. Please check your details.";
          if (data.detail) {
            errMsg = typeof data.detail === "string"
              ? data.detail
              : (data.detail[0] && data.detail[0].msg) || errMsg;
          }
          setStatusBox(statusEl, errMsg, true);
          return;
        }

        form.reset();
        setStatusBox(
          statusEl,
          "Thank you! Your consultation request (#" + data.id + ") has been submitted.",
          false
        );
      } catch (_err) {
        setStatusBox(
          statusEl,
          "Server unreachable. Please try again or call +91-9953557922.",
          true
        );
      } finally {
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.textContent = originalText;
        }
      }
    });
  }

  function bindNewsletterForms() {
    var forms = document.querySelectorAll(".newsletter form");
    forms.forEach(function (form) {
      form.addEventListener("submit", async function (event) {
        event.preventDefault();
        var input = form.querySelector(".news-input, input[type='email'], input[type='text']");
        var email = input ? input.value.trim() : "";

        var statusEl = form.parentElement.querySelector(".newsletter-status");
        if (!statusEl) {
          statusEl = document.createElement("div");
          statusEl.className = "newsletter-status";
          statusEl.style.marginTop = "8px";
          statusEl.style.fontSize = "12px";
          form.parentElement.appendChild(statusEl);
        }

        if (!email) {
          statusEl.style.color = "#ff8080";
          statusEl.textContent = "Please enter a valid email address.";
          return;
        }

        try {
          var res = await fetch(API_BASE + "/newsletter", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email: email })
          });
          var data = await res.json().catch(function () { return {}; });
          if (!res.ok) {
            statusEl.style.color = "#ff8080";
            statusEl.textContent = "Please enter a valid email address.";
            return;
          }
          if (input) input.value = "";
          statusEl.style.color = "#8ce99a";
          statusEl.textContent = data.message || "Subscribed successfully.";
        } catch (_err) {
          statusEl.style.color = "#ff8080";
          statusEl.textContent = "Unable to connect right now. Please try again.";
        }
      });
    });
  }

  function bindMobileNavDropdowns() {
    var toggles = document.querySelectorAll(".custom-navbar li.dropdown > a");
    toggles.forEach(function (toggle) {
      toggle.addEventListener("click", function (event) {
        if (window.innerWidth <= 767) {
          event.preventDefault();
          event.stopPropagation();
          var parentLi = toggle.parentElement;
          if (!parentLi) return;
          var isOpen = parentLi.classList.contains("open");
          document.querySelectorAll(".custom-navbar li.dropdown.open").forEach(function (item) {
            item.classList.remove("open");
          });
          if (!isOpen) {
            parentLi.classList.add("open");
          }
        }
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    bindContactForm();
    bindNewsletterForms();
    bindMobileNavDropdowns();
  });
})();
