const grid = document.querySelector("#vehicleGrid");
const resultCount = document.querySelector("#resultCount");
const emptyState = document.querySelector("#emptyState");

const controls = {
  search: document.querySelector("#searchModel"),
  maxPrice: document.querySelector("#maxPrice"),
  minYear: document.querySelector("#minYear"),
  minCc: document.querySelector("#minCc"),
  maxCc: document.querySelector("#maxCc"),
  minRating: document.querySelector("#minRating"),
  age: document.querySelector("#age"),
  sort: document.querySelector("#sortBy")
};

function selectedRadio(name) {
  return document.querySelector(`input[name="${name}"]:checked`)?.value || "";
}

function buildQuery() {
  const params = new URLSearchParams();
  const values = {
    category: selectedRadio("category"),
    condition: selectedRadio("condition"),
    max_price: controls.maxPrice.value,
    min_year: controls.minYear.value,
    min_cc: controls.minCc.value,
    max_cc: controls.maxCc.value,
    min_rating: controls.minRating.value,
    age: controls.age.value,
    search: controls.search.value.trim(),
    sort: controls.sort.value
  };
  Object.entries(values).forEach(([key, value]) => {
    if (value !== "") params.set(key, value);
  });
  return params.toString();
}

function vehicleCard(vehicle) {
  const categoryLabel = vehicle.category === "car" ? "CAR" : "MOTORCYCLE";
  return `
    <article class="vehicle-card">
      <div class="vehicle-image">
        <img src="${vehicle.image_url}" alt="${vehicle.model}" loading="lazy"
             onerror="this.src='https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?auto=format&fit=crop&w=1000&q=80'">
        <span class="vehicle-badge">${vehicle.condition}</span>
      </div>
      <div class="vehicle-info">
        <div class="vehicle-topline"><span class="vehicle-type">${categoryLabel} · ${vehicle.year}</span><span class="rating">★ ${Number(vehicle.rating).toFixed(1)}</span></div>
        <h3>${vehicle.model}</h3>
        <p class="vehicle-description">${vehicle.description}</p>
        <div class="specs"><span>♙ ${vehicle.capacity} seats</span><span>⚙ ${vehicle.engine_cc} cc</span><span>Age ${vehicle.minimum_age}+</span></div>
        <div class="vehicle-bottom"><div class="price">$${Number(vehicle.price_per_day).toFixed(0)}<small> / day</small></div>
          <button class="book-button" data-book="${vehicle.id}" data-model="${vehicle.model}">Enquire ↗</button></div>
      </div>
    </article>`;
}

async function loadVehicles() {
  grid.innerHTML = '<div class="loading">Updating the collection…</div>';
  try {
    const response = await fetch(`/api/vehicles?${buildQuery()}`);
    if (!response.ok) throw new Error("Could not load vehicles.");
    const vehicles = await response.json();
    resultCount.textContent = `${vehicles.length} vehicle${vehicles.length === 1 ? "" : "s"} available`;
    grid.innerHTML = vehicles.map(vehicleCard).join("");
    emptyState.hidden = vehicles.length !== 0;
  } catch (error) {
    grid.innerHTML = `<p class="empty-state">Unable to connect to the server. Make sure the Flask app is running.</p>`;
    resultCount.textContent = "Collection unavailable";
  }
}

let debounceTimer;
function scheduleLoad() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(loadVehicles, 220);
}
Object.values(controls).forEach(control => {
  control.addEventListener("input", scheduleLoad);
  control.addEventListener("change", scheduleLoad);
});
document.querySelectorAll('input[name="category"],input[name="condition"]').forEach(input => input.addEventListener("change", loadVehicles));
controls.maxPrice.addEventListener("input", () => {
  document.querySelector("#budgetValue").textContent = `$${controls.maxPrice.value}`;
});

document.querySelector("#resetFilters").addEventListener("click", () => {
  document.querySelector('input[name="category"][value=""]').checked = true;
  document.querySelector('input[name="condition"][value=""]').checked = true;
  controls.search.value = "";
  controls.maxPrice.value = 350;
  controls.minYear.value = "";
  controls.minCc.value = "";
  controls.maxCc.value = "";
  controls.minRating.value = "";
  controls.age.value = "";
  controls.sort.value = "recommended";
  document.querySelector("#budgetValue").textContent = "$350";
  loadVehicles();
});

document.querySelectorAll("[data-category-link]").forEach(link => {
  link.addEventListener("click", () => {
    const category = link.dataset.categoryLink;
    document.querySelector(`input[name="category"][value="${category}"]`).checked = true;
    loadVehicles();
  });
});

document.querySelector("#quickSearch").addEventListener("click", () => {
  const category = document.querySelector("#quickCategory").value;
  const condition = document.querySelector("#quickCondition").value;
  const budget = document.querySelector("#quickBudget").value;
  document.querySelector(`input[name="category"][value="${category}"]`).checked = true;
  document.querySelector(`input[name="condition"][value="${condition}"]`).checked = true;
  controls.maxPrice.value = budget || 350;
  document.querySelector("#budgetValue").textContent = `$${controls.maxPrice.value}`;
  loadVehicles();
  document.querySelector("#fleet").scrollIntoView({behavior:"smooth"});
});

const bookingDialog = document.querySelector("#bookingDialog");
document.addEventListener("click", event => {
  const button = event.target.closest("[data-book]");
  if (!button) return;
  document.querySelector("#bookingVehicleId").value = button.dataset.book;
  document.querySelector("#bookingTitle").textContent = button.dataset.model;
  document.querySelector("#bookingMessage").textContent = "";
  bookingDialog.showModal();
});

document.querySelector("#bookingForm").addEventListener("submit", async event => {
  event.preventDefault();
  const message = document.querySelector("#bookingMessage");
  const payload = {
    vehicle_id: document.querySelector("#bookingVehicleId").value,
    customer_name: document.querySelector("#customerName").value,
    customer_email: document.querySelector("#customerEmail").value,
    start_date: document.querySelector("#startDate").value,
    end_date: document.querySelector("#endDate").value
  };
  message.textContent = "Sending request…";
  try {
    const response = await fetch("/api/bookings", {
      method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify(payload)
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Request failed.");
    message.textContent = `${data.message} Reference #${data.booking_id}.`;
    event.target.reset();
  } catch (error) { message.textContent = error.message; }
});

document.querySelector("#membershipForm").addEventListener("submit", async event => {
  event.preventDefault();
  const message = document.querySelector("#membershipMessage");
  const email = document.querySelector("#memberEmail").value;
  try {
    const response = await fetch("/api/membership", {
      method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify({email})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Unable to submit.");
    message.textContent = data.message;
    event.target.reset();
  } catch (error) { message.textContent = error.message; }
});

loadVehicles();
