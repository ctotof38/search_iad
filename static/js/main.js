function syncToggleButton() {
    const formBody = document.getElementById('form-body');
    const toggleBtn = document.getElementById('toggle-btn');
    if (!formBody || !toggleBtn) return;

    const isHidden = window.getComputedStyle(formBody).display === 'none';
    toggleBtn.textContent = isHidden ? '▼ Déplier' : '▲ Replier';
}

function toggleForm() {
    const formBody = document.getElementById('form-body');
    const toggleBtn = document.getElementById('toggle-btn');
    if (!formBody || !toggleBtn) return;

    const isHidden = window.getComputedStyle(formBody).display === 'none';
    if (isHidden) {
        formBody.style.display = 'block';
        toggleBtn.textContent = '▲ Replier';
    } else {
        formBody.style.display = 'none';
        toggleBtn.textContent = '▼ Déplier';
    }
}

function handlePaste(event) {
    event.preventDefault();
    const pastedText = (event.clipboardData || window.clipboardData).getData('text');
    const cleanText = pastedText.replace(/[\r\n]+/g, '').trim();

    const textarea = event.target;
    textarea.value = cleanText;

    textarea.selectionStart = 0;
    textarea.selectionEnd = 0;
    textarea.scrollLeft = 0;
}

function handleKeyDown(event) {
    if (event.key === 'Enter') {
        event.preventDefault();
        const form = document.getElementById('search-form');
        if (form.requestSubmit) {
            form.requestSubmit();
        } else {
            form.submit();
        }
    }
}

function updateRowsCount() {
    const rows = document.querySelectorAll("#buyers-table tbody tr");
    let visibleCount = 0;
    rows.forEach(row => {
        if (window.getComputedStyle(row).display !== "none") {
            visibleCount++;
        }
    });
    const countSpan = document.getElementById("buyers-count");
    if (countSpan) {
        countSpan.textContent = visibleCount;
    }
}

document.addEventListener("DOMContentLoaded", function() {
    syncToggleButton();

    const autoSearch = document.body.getAttribute("data-auto-search") === "true";
    const form = document.getElementById("search-form");

    if (autoSearch && form) {
        form.style.display = 'none';
        const loadingEl = document.getElementById('loading');
        if (loadingEl) loadingEl.style.display = 'block';
        return;
    }

    const table = document.getElementById("buyers-table");
    if (!table) {
        return;
    }

    const formBody = document.getElementById('form-body');
    if (formBody && window.getComputedStyle(formBody).display !== 'none') {
        toggleForm();
    } else {
        syncToggleButton();
    }

    const rows = table.querySelectorAll("tbody tr");
    const typesSet = new Set();
    const locationsSet = new Set();

    rows.forEach(row => {
        const typeVal = row.getAttribute("data-property-type");
        if (typeVal) {
            typeVal.split(',').forEach(t => {
                const cleanT = t.trim();
                if (cleanT) typesSet.add(cleanT);
            });
        }

        const locVal = row.getAttribute("data-location");
        if (locVal) {
            locVal.split(',').forEach(l => {
                const cleanL = l.trim();
                if (cleanL) locationsSet.add(cleanL);
            });
        }
    });

    const typesContainer = document.getElementById("types-checkboxes");
    if (typesContainer) {
        Array.from(typesSet).sort((a, b) => a.localeCompare(b, 'fr', { sensitivity: 'base' })).forEach(val => {
            const label = document.createElement("label");
            label.className = "checkbox-item";

            const checkbox = document.createElement("input");
            checkbox.type = "checkbox";
            checkbox.name = "filter-type-cb";
            checkbox.value = val.toLowerCase();
            checkbox.onchange = applyFilters;

            label.appendChild(checkbox);
            label.appendChild(document.createTextNode(val));
            typesContainer.appendChild(label);
        });
    }

    const locContainer = document.getElementById("locations-checkboxes");
    if (locContainer) {
        Array.from(locationsSet).sort((a, b) => a.localeCompare(b, 'fr', { sensitivity: 'base' })).forEach(val => {
            const label = document.createElement("label");
            label.className = "checkbox-item";

            const checkbox = document.createElement("input");
            checkbox.type = "checkbox";
            checkbox.name = "filter-loc-cb";
            checkbox.value = val.toLowerCase();
            checkbox.onchange = applyFilters;

            label.appendChild(checkbox);
            label.appendChild(document.createTextNode(val));
            locContainer.appendChild(label);
        });
    }

    const roomsSelect = document.getElementById("filter-min-rooms");
    if (roomsSelect && roomsSelect.options.length <= 1) {
        for (let i = 1; i <= 10; i++) {
            const opt = document.createElement("option");
            opt.value = i;
            opt.textContent = i;
            roomsSelect.appendChild(opt);
        }
    }

    updateRowsCount();
});

function applyFilters() {
    const checkedTypes = Array.from(document.querySelectorAll('input[name="filter-type-cb"]:checked'))
                              .map(cb => cb.value);

    const checkedLocs = Array.from(document.querySelectorAll('input[name="filter-loc-cb"]:checked'))
                             .map(cb => cb.value);

    const maxBudgetInput = document.getElementById("filter-max-budget").value;
    const maxBudgetLimit = maxBudgetInput !== "" ? parseFloat(maxBudgetInput) : null;

    const minAreaInput = document.getElementById("filter-min-area").value;
    const minAreaLimit = minAreaInput !== "" ? parseFloat(minAreaInput) : null;

    const minRoomsInput = document.getElementById("filter-min-rooms").value;
    const minRoomsLimit = minRoomsInput !== "" ? parseInt(minRoomsInput, 10) : null;

    const rows = document.querySelectorAll("#buyers-table tbody tr");

    rows.forEach(row => {
        const rowType = (row.getAttribute("data-property-type") || "").toLowerCase();
        const rowLoc = (row.getAttribute("data-location") || "").toLowerCase();

        const rowBudgetStr = row.getAttribute("data-max-budget");
        const rowAreaStr = row.getAttribute("data-min-area");
        const rowRoomsStr = row.getAttribute("data-min-rooms");

        const matchType = checkedTypes.length === 0 || checkedTypes.some(t => rowType.includes(t));
        const matchLoc = checkedLocs.length === 0 || checkedLocs.some(l => rowLoc.includes(l));

        let matchBudget = true;
        if (maxBudgetLimit !== null) {
            if (rowBudgetStr === "") {
                matchBudget = true;
            } else {
                const rowBudget = parseFloat(rowBudgetStr);
                matchBudget = !isNaN(rowBudget) && rowBudget >= maxBudgetLimit;
            }
        }

        let matchArea = true;
        if (minAreaLimit !== null) {
            if (rowAreaStr === "") {
                matchArea = true;
            } else {
                const rowArea = parseFloat(rowAreaStr);
                matchArea = !isNaN(rowArea) && rowArea <= minAreaLimit;
            }
        }

        let matchRooms = true;
        if (minRoomsLimit !== null) {
            if (rowRoomsStr === "") {
                matchRooms = true;
            } else {
                const rowRooms = parseInt(rowRoomsStr, 10);
                matchRooms = !isNaN(rowRooms) && rowRooms <= minRoomsLimit;
            }
        }

        if (matchType && matchLoc && matchBudget && matchArea && matchRooms) {
            row.style.display = "";
        } else {
            row.style.display = "none";
        }
    });

    updateRowsCount();
}

function resetFilters() {
    document.querySelectorAll('input[name="filter-type-cb"], input[name="filter-loc-cb"]').forEach(cb => {
        cb.checked = false;
    });
    document.getElementById("filter-max-budget").value = "";
    document.getElementById("filter-min-area").value = "";
    document.getElementById("filter-min-rooms").value = "";
    applyFilters();
}

function showLoading(event) {
    event.preventDefault();

    const formEl = document.getElementById('search-form');
    if (formEl) formEl.style.display = 'none';

    const loadingEl = document.getElementById('loading');
    if (loadingEl) loadingEl.style.display = 'block';

    setTimeout(function() {
        if (formEl) {
            HTMLFormElement.prototype.submit.call(formEl);
        }
    }, 100);
}