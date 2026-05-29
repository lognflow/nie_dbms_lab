const flash = JSON.parse(document.body.dataset.flash || "[]");
const toastRoot = document.getElementById("toast-root");

function showToast(type, message) {
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    
    const iconContainer = document.createElement("div");
    iconContainer.className = "toast-icon-container";
    if (type === "success") {
        iconContainer.innerHTML = `
            <svg class="toast-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                <polyline points="20 6 9 17 4 12"></polyline>
            </svg>`;
    } else {
        iconContainer.innerHTML = `
            <svg class="toast-svg-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>`;
    }
    toast.appendChild(iconContainer);

    const textSpan = document.createElement("span");
    textSpan.className = "toast-message";
    textSpan.textContent = message;
    toast.appendChild(textSpan);
    
    const okBtn = document.createElement("button");
    okBtn.className = "toast-ok-btn";
    okBtn.textContent = "OK";
    okBtn.addEventListener("click", () => {
        toast.remove();
    });
    toast.appendChild(okBtn);
    
    toastRoot.appendChild(toast);
}

flash.forEach((item) => showToast(item.type, item.message));

const venueSelect = document.getElementById("venueSelect");
const capacityDisplay = document.getElementById("capacityDisplay");

function updateCapacity() {
    if (!venueSelect || !capacityDisplay) return;
    const option = venueSelect.selectedOptions[0];
    const capacity = option?.dataset.capacity;
    capacityDisplay.value = capacity ? `${capacity} seats` : "Select a venue";
}

venueSelect?.addEventListener("change", updateCapacity);
updateCapacity();

const cancelDialog = document.getElementById("cancelDialog");
const cancelBookingId = document.getElementById("cancelBookingId");

document.querySelectorAll("[data-cancel-open]").forEach((button) => {
    button.addEventListener("click", () => {
        cancelBookingId.value = button.dataset.booking;
        cancelDialog.showModal();
    });
});

document.querySelector("[data-cancel-close]")?.addEventListener("click", () => {
    cancelDialog.close();
});
