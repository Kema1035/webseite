async function loadDetails() {
    const params = new URLSearchParams(window.location.search);
    const id = params.get("id");

    const response = await fetch("/api/entries/" + id);
    const e = await response.json();

    const container = document.getElementById("details");

    container.innerHTML = `
        <h1>${e.name}</h1>
        <p><b>Typ:</b> ${e.type}</p>
        <p><b>Organisation:</b> ${e.organization}</p>
        <p><b>Email:</b> ${e.email}</p>
        <p><b>Ort:</b> ${e.city}</p>
        <p>${e.description}</p>
        <br>
        <a href="index.html">← Zurück</a>
    `;
}

loadDetails();