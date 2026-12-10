const csrfToken = document
    .querySelector('meta[name="csrf-token"]')
    .getAttribute('content');

async function deleteOrder(orderId) {

    const response = await fetch(`/api/orders/${orderId}/delete`, {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded"
        },
        body: `csrf_token=${encodeURIComponent(csrfToken)}`
    });

    const data = await response.json();

    if (response.ok) {

        location.reload();

    } else {

        alert(data.error);

    }
}


document.querySelectorAll(".delete-btn").forEach(button => {

    button.addEventListener("click", () => {

        const orderId = button.dataset.orderId;

        deleteOrder(orderId);

    });

});
