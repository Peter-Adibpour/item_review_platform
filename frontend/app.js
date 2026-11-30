const API_BASE = "http://127.0.0.1:8000";

const DEMO_USERS = {
  member: { username: "member", role: "member", token: "member-demo-token" },
  admin: { username: "admin", role: "admin", token: "admin-demo-token" },
};

const state = {
  userKey: "member",
  items: [],
  reviews: [],
  selectedItemId: null,
  loadFailed: false,
};

const els = {
  userSwitcher: document.getElementById("user-switcher"),
  roleBadge: document.getElementById("role-badge"),
  banner: document.getElementById("status-banner"),
  refreshButton: document.getElementById("refresh-button"),
  itemList: document.getElementById("item-list"),
  catalogEmpty: document.getElementById("catalog-empty"),
  detailEmpty: document.getElementById("detail-empty"),
  detail: document.getElementById("detail"),
  detailMeta: document.getElementById("detail-meta"),
  detailName: document.getElementById("detail-name"),
  detailCategory: document.getElementById("detail-category"),
  detailDescription: document.getElementById("detail-description"),
  detailAverage: document.getElementById("detail-average"),
  reviewList: document.getElementById("review-list"),
  reviewsEmpty: document.getElementById("reviews-empty"),
  itemForm: document.getElementById("item-form"),
  itemFormError: document.getElementById("item-form-error"),
  reviewForm: document.getElementById("review-form"),
  reviewFormError: document.getElementById("review-form-error"),
  reviewTarget: document.getElementById("review-target"),
  reviewSubmit: document.getElementById("review-submit"),
};

function currentUser() {
  return DEMO_USERS[state.userKey];
}

function authHeaders(extra) {
  return {
    Authorization: `Bearer ${currentUser().token}`,
    ...extra,
  };
}

function showBanner(message, isError) {
  els.banner.hidden = !message;
  els.banner.textContent = message || "";
  els.banner.classList.toggle("error", Boolean(isError));
}

function showFormError(element, message) {
  element.hidden = !message;
  element.textContent = message || "";
}

function formatApiError(payload, status) {
  const detail = payload && payload.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail
      .map((entry) => {
        const location = Array.isArray(entry.loc)
          ? entry.loc.filter((part) => part !== "body").join(".")
          : "";
        const message = entry.msg || "Invalid value";
        return location ? `${location}: ${message}` : message;
      })
      .join(" ");
  }
  return `Request failed (${status})`;
}

async function api(path, options) {
  const settings = options || {};
  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      method: settings.method || "GET",
      headers: authHeaders(settings.body ? { "Content-Type": "application/json" } : {}),
      body: settings.body ? JSON.stringify(settings.body) : undefined,
    });
  } catch (error) {
    throw new Error(
      `Could not reach the API at ${API_BASE}. Start the backend, then open this page from http://127.0.0.1:5500 or http://localhost:5500.`
    );
  }

  if (!response.ok) {
    let payload = null;
    try {
      payload = await response.json();
    } catch (error) {
      payload = null;
    }
    throw new Error(formatApiError(payload, response.status));
  }

  if (response.status === 204) {
    return null;
  }
  return response.json();
}

function reviewsForItem(itemId) {
  return state.reviews.filter((review) => review.item_id === itemId);
}

function averageRating(itemId) {
  const reviews = reviewsForItem(itemId);
  if (reviews.length === 0) {
    return null;
  }
  const total = reviews.reduce((sum, review) => sum + review.rate, 0);
  return total / reviews.length;
}

function formatAverage(value) {
  if (value === null) {
    return "No ratings yet";
  }
  return `Average rating ${value.toFixed(1)} / 10`;
}

function formatWhen(value) {
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) {
    return value;
  }
  return parsed.toLocaleString();
}

function renderCatalog() {
  els.itemList.replaceChildren();
  els.catalogEmpty.hidden = state.loadFailed || state.items.length > 0;

  state.items.forEach((item) => {
    const average = averageRating(item.item_id);
    const button = document.createElement("button");
    button.type = "button";
    button.className = "item-button";
    if (item.item_id === state.selectedItemId) {
      button.classList.add("active");
    }

    const name = document.createElement("strong");
    name.textContent = item.item_name;
    const meta = document.createElement("span");
    meta.textContent = `${item.item_category} · ${formatAverage(average)}`;
    button.append(name, meta);
    button.addEventListener("click", () => {
      state.selectedItemId = item.item_id;
      render();
    });
    els.itemList.append(button);
  });
}

function renderDetail() {
  const item = state.items.find((entry) => entry.item_id === state.selectedItemId);
  const hasItem = Boolean(item);
  els.detail.hidden = !hasItem;
  els.detailEmpty.hidden = hasItem;
  els.reviewSubmit.disabled = !hasItem;

  if (!hasItem) {
    els.reviewTarget.textContent = "Select an item before submitting a review.";
    return;
  }

  els.detailName.textContent = item.item_name;
  els.detailCategory.textContent = item.item_category;
  els.detailDescription.textContent = item.item_description;
  els.detailMeta.textContent = `Item #${item.item_id} · owner #${item.item_owner} · ${formatWhen(item.created_at)}`;
  els.detailAverage.textContent = formatAverage(averageRating(item.item_id));
  els.reviewTarget.textContent = `Reviewing “${item.item_name}”.`;

  const reviews = reviewsForItem(item.item_id);
  els.reviewList.replaceChildren();
  els.reviewsEmpty.hidden = reviews.length > 0;

  reviews.forEach((review) => {
    const card = document.createElement("li");
    card.className = "review-card";
    const heading = document.createElement("strong");
    heading.textContent = `${review.rate} / 10 · user #${review.user_id}`;
    const body = document.createElement("p");
    body.textContent = review.review_text;
    const when = document.createElement("span");
    when.textContent = formatWhen(review.created_at);
    card.append(heading, body, when);
    els.reviewList.append(card);
  });
}

function render() {
  els.roleBadge.textContent = currentUser().role;
  renderCatalog();
  renderDetail();
}

async function loadCatalog() {
  showBanner("Loading items and reviews…", false);
  const [items, reviews] = await Promise.all([
    api("/items"),
    api("/reviews"),
  ]);
  state.loadFailed = false;
  state.items = items;
  state.reviews = reviews;
  if (state.selectedItemId !== null && !items.some((item) => item.item_id === state.selectedItemId)) {
    state.selectedItemId = null;
  }
  showBanner(`Signed in as ${currentUser().username} (${currentUser().role}).`, false);
  render();
}

async function refresh() {
  try {
    await loadCatalog();
  } catch (error) {
    state.loadFailed = true;
    showBanner(error.message, true);
    render();
  }
}

els.userSwitcher.addEventListener("change", () => {
  state.userKey = els.userSwitcher.value;
  refresh();
});

els.refreshButton.addEventListener("click", refresh);

els.itemForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showFormError(els.itemFormError, "");
  const data = new FormData(els.itemForm);
  const body = {
    item_name: String(data.get("item_name") || ""),
    item_category: String(data.get("item_category") || "item"),
    item_description: String(data.get("item_description") || ""),
  };

  try {
    const created = await api("/items", { method: "POST", body });
    els.itemForm.reset();
    document.getElementById("item-category").value = "item";
    state.selectedItemId = created.item_id;
    await loadCatalog();
  } catch (error) {
    showFormError(els.itemFormError, error.message);
  }
});

els.reviewForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showFormError(els.reviewFormError, "");
  if (state.selectedItemId === null) {
    showFormError(els.reviewFormError, "Select an item before submitting a review.");
    return;
  }

  const data = new FormData(els.reviewForm);
  const body = {
    item_id: state.selectedItemId,
    rate: Number(data.get("rate")),
    review_text: String(data.get("review_text") || ""),
  };

  try {
    await api("/reviews", { method: "POST", body });
    els.reviewForm.reset();
    document.getElementById("review-rate").value = "0";
    await loadCatalog();
  } catch (error) {
    showFormError(els.reviewFormError, error.message);
  }
});

refresh();
