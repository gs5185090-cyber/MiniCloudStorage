// validation.js
// Client-side validation. This is a convenience layer only — the
// server (utils/validators.py + controllers) re-validates everything,
// since client-side checks can always be bypassed.

function attachRegisterValidation(formId) {
    const form = document.getElementById(formId);
    if (!form) return;

    form.addEventListener("submit", function (e) {
        const password = form.password.value;
        const confirm = form.confirm_password.value;

        if (password.length < 8) {
            alert("Password must be at least 8 characters long.");
            e.preventDefault();
            return;
        }
        if (password !== confirm) {
            alert("Passwords do not match.");
            e.preventDefault();
        }
    });
}

const ALLOWED_EXTENSIONS = ["pdf", "docx", "png", "jpg", "jpeg", "zip"];
const MAX_UPLOAD_BYTES = 20 * 1024 * 1024; // 20 MB, mirrors config.py

function attachUploadValidation(formId, fileInputId, errorElId) {
    const form = document.getElementById(formId);
    const input = document.getElementById(fileInputId);
    const errorEl = document.getElementById(errorElId);
    if (!form || !input) return;

    form.addEventListener("submit", function (e) {
        errorEl.textContent = "";
        const file = input.files[0];

        if (!file) {
            errorEl.textContent = "Please choose a file.";
            e.preventDefault();
            return;
        }

        const ext = file.name.split(".").pop().toLowerCase();
        if (!ALLOWED_EXTENSIONS.includes(ext)) {
            errorEl.textContent = "Unsupported file type. Allowed: PDF, DOCX, PNG, JPG, ZIP.";
            e.preventDefault();
            return;
        }

        if (file.size > MAX_UPLOAD_BYTES) {
            errorEl.textContent = "File exceeds the 20 MB limit.";
            e.preventDefault();
        }
    });
}
