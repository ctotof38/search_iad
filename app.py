#!/usr/init/env python
# -*- coding: utf-8 -*-

import os
import json
from datetime import datetime
from flask import Flask, render_template_string, request
import requests
from data.buyer import Buyer
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

base_url = os.getenv("BASE_URL")
debug_mode = os.getenv("DEBUG_MODE", "false").lower() == "true"

def save_to_debug_file(endpoint_name, data):
    """Enregistre ou ajoute le résultat JSON dans un fichier unique sous /tmp si le debug est actif."""
    if not debug_mode:
        return
    
    debug_file = "/tmp/api_debug_responses.json"
    all_data = {}
    
    if os.path.exists(debug_file):
        try:
            with open(debug_file, "r", encoding="utf-8") as f:
                all_data = json.load(f)
        except Exception:
            all_data = {}
            
    timestamp = datetime.now().isoformat()
    if endpoint_name not in all_data:
        all_data[endpoint_name] = []
        
    all_data[endpoint_name].append({
        "timestamp": timestamp,
        "response_data": data
    })
    
    with open(debug_file, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=4)

def get_buyers(base_url, headers):
    projects_url = f"{base_url}/api/buyer_project/projects?archived=0&project_status=1&project_status=5"
    response = requests.get(projects_url, headers=headers)
    response.raise_for_status()
    projects = response.json()
    save_to_debug_file("projects_list", projects)
    return projects

def add_details(base_url, headers, id, buyer: Buyer):
    detail_url = f"{base_url}/api/buyer_project/projects/{id}"
    try:
        detail_resp = requests.get(detail_url, headers=headers)
        if detail_resp.status_code == 200:
            detail_data = detail_resp.json()
            buyer.add_details(detail_data)
            save_to_debug_file("project_details", detail_data)
    except requests.exceptions.RequestException:
        pass

HTML_TEMPLATE = """
<!doctype html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <title>Export Projets Acquéreurs</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 30px; background-color: #f4f7f6; color: #333; }
        h1, h2 { color: #2c3e50; }
        form { background: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; }
        textarea { width: 100%; height: 140px; padding: 10px; font-family: monospace; font-size: 13px; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; resize: vertical; }
        .checkbox-container { margin: 15px 0; display: flex; align-items: center; gap: 8px; font-size: 14px; cursor: pointer; }
        .checkbox-container input { width: 16px; height: 16px; cursor: pointer; }
        button { background-color: #3498db; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; font-size: 15px; }
        button:hover { background-color: #2980b9; }
        
        #loading { display: none; text-align: center; margin: 40px 0; }
        .spinner {
            border: 6px solid #f3f3f3;
            border-top: 6px solid #3498db;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 0 auto 15px auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .filters-bar { margin-bottom: 15px; display: flex; gap: 15px; align-items: center; background: #fff; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
        .filters-bar select { padding: 6px 10px; border-radius: 4px; border: 1px solid #ccc; font-size: 13px; background: #fff; }
        .filters-bar button { background-color: #e74c3c; padding: 6px 12px; font-size: 13px; }
        .filters-bar button:hover { background-color: #c0392b; }

        table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        th, td { border: 1px solid #e0e0e0; padding: 12px; text-align: left; font-size: 13px; vertical-align: top; }
        th { background-color: #3498db; color: white; }
        tr:nth-child(even) { background-color: #f9f9f9; }
        
        tr.terminated-row { background-color: #fef9e7 !important; }

        .error { color: #c0392b; background-color: #fadbd8; border: 1px solid #f5b7b1; padding: 12px; border-radius: 4px; margin-bottom: 20px; }
        .debug-info { background: #e8f8f5; border: 1px solid #a3e4d7; padding: 10px; border-radius: 4px; margin-bottom: 20px; font-size: 13px; color: #117a65; }
    </style>
</head>
<body>
    <h1>Interface de consultation - Acquéreurs</h1>
    
    {% if debug_active %}
        <div class="debug-info"><strong>Mode Debug Actif :</strong> Les réponses JSON des requêtes sont enregistrées dans <code>/tmp/api_debug_responses.json</code></div>
    {% endif %}
    
    <!-- Ajout d'un ID au formulaire pour le cibler en JS -->
    <form id="search-form" method="POST" onsubmit="showLoading(event)">
        <label for="token"><strong>Token Applicatif</strong></label><br><br>
        <textarea name="token" id="token" required placeholder="Collez votre token ici..." onfocus="this.value=''">{{ token|default('') }}</textarea><br>
        
        <div class="checkbox-container">
            <input type="checkbox" name="include_terminated" id="include_terminated" {% if include_terminated %}checked{% endif %}>
            <label for="include_terminated">Inclure les projets terminés</label>
        </div>

        <button type="submit" id="submit-btn">Lancer les requêtes et afficher le tableau</button>
    </form>

    <div id="loading">
        <div class="spinner"></div>
        <p><strong>Requêtes en cours auprès de l'API, veuillez patienter...</strong></p>
    </div>

    {% if error %}
        <div class="error"><strong>Erreur :</strong> {{ error }}</div>
    {% endif %}

    {% if buyers_list %}
        <h2>Résultats</h2>

        <div class="filters-bar">
            <div>
                <label for="filter-type"><strong>Filtrer par Type de bien :</strong></label>
                <select id="filter-type" onchange="applyFilters()">
                    <option value="">-- Tous --</option>
                </select>
            </div>
            <div>
                <label for="filter-location"><strong>Filtrer par Localisation :</strong></label>
                <select id="filter-location" onchange="applyFilters()">
                    <option value="">-- Toutes --</option>
                </select>
            </div>
            <button type="button" onclick="resetFilters()">Annuler les filtres</button>
        </div>

        <table id="buyers-table">
            <thead>
                <tr>
                    <th>Prénom(s)</th>
                    <th>Nom(s)</th>
                    <th>Téléphone(s)</th>
                    <th>Email(s)</th>
                    <th>Types de biens</th>
                    <th>Localisations</th>
                    <th>Budget Max</th>
                    <th>Surface Min</th>
                    <th>Chambres Min</th>
                    <th>Pièces Min</th>
                    <th>Notes Personnelles</th>
                </tr>
            </thead>
            <tbody>
                {% for buyer in buyers_list %}
                <tr class="{% if buyer.status and buyer.status.strip().lower() == 'terminated' %}terminated-row{% endif %}"
                    data-property-type="{{ buyer.property_types_str or '' }}"
                    data-location="{{ buyer.locations_str or '' }}">
                    <td>
                        {% for c in buyer.contacts %}
                            {{ c.first_name or '' }}<br>
                        {% endfor %}
                    </td>
                    <td>
                        {% for c in buyer.contacts %}
                            {{ c.last_name or '' }}<br>
                        {% endfor %}
                    </td>
                    <td>
                        {% for c in buyer.contacts %}
                            {{ c.phone_number or '' }}<br>
                        {% endfor %}
                    </td>
                    <td>
                        {% for c in buyer.contacts %}
                            {{ c.email or '' }}<br>
                        {% endfor %}
                    </td>
                    <td class="col-type">{{ buyer.property_types_str or '' }}</td>
                    <td class="col-location">{{ buyer.locations_str or '' }}</td>
                    <td>{{ buyer.max_budget or '' }}</td>
                    <td>{{ buyer.min_area or '' }}</td>
                    <td>{{ buyer.min_number_of_bedrooms or '' }}</td>
                    <td>{{ buyer.min_number_of_rooms or '' }}</td>
                    <td>{{ buyer.personal_notes or '' }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    {% endif %}

    <script>
        document.addEventListener("DOMContentLoaded", function() {
            const table = document.getElementById("buyers-table");
            if (!table) return;

            const rows = table.querySelectorAll("tbody tr");
            const typesSet = new Set();
            const locationsSet = new Set();

            rows.forEach(row => {
                const typeVal = row.getAttribute("data-property-type");
                const locVal = row.getAttribute("data-location");
                if (typeVal) typesSet.add(typeVal.trim());
                if (locVal) locationsSet.add(locVal.trim());
            });

            const typeSelect = document.getElementById("filter-type");
            if (typeSelect) {
                typesSet.forEach(val => {
                    let opt = document.createElement("option");
                    opt.value = val;
                    opt.textContent = val;
                    typeSelect.appendChild(opt);
                });
            }

            const locSelect = document.getElementById("filter-location");
            if (locSelect) {
                locationsSet.forEach(val => {
                    let opt = document.createElement("option");
                    opt.value = val;
                    opt.textContent = val;
                    locSelect.appendChild(opt);
                });
            }
        });

        function applyFilters() {
            const typeEl = document.getElementById("filter-type");
            const locEl = document.getElementById("filter-location");
            if (!typeEl || !locEl) return;

            const selectedType = typeEl.value.toLowerCase();
            const selectedLoc = locEl.value.toLowerCase();
            const rows = document.querySelectorAll("#buyers-table tbody tr");

            rows.forEach(row => {
                const rowType = (row.getAttribute("data-property-type") || "").toLowerCase();
                const rowLoc = (row.getAttribute("data-location") || "").toLowerCase();

                const matchType = !selectedType || rowType.includes(selectedType);
                const matchLoc = !selectedLoc || rowLoc.includes(selectedLoc);

                row.style.display = (matchType && matchLoc) ? "" : "none";
            });
        }

        function resetFilters() {
            const typeEl = document.getElementById("filter-type");
            const locEl = document.getElementById("filter-location");
            if (typeEl) typeEl.value = "";
            if (locEl) locEl.value = "";
            applyFilters();
        }

        function showLoading(event) {
            event.preventDefault();
            
            // Masque le formulaire pour forcer la visibilité immédiate du loader
            const formEl = document.getElementById('search-form');
            if (formEl) formEl.style.display = 'none';

            // Affiche le bloc de chargement
            const loadingEl = document.getElementById('loading');
            if (loadingEl) loadingEl.style.display = 'block';
            
            // Envoie le formulaire après un court délai pour laisser le navigateur rendre l'animation
            setTimeout(function() {
                event.target.submit();
            }, 100);
        }
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    buyers_list = []
    error = None
    token = ""
    include_terminated = False

    if request.method == "POST":
        token = request.form.get("token", "").strip()
        include_terminated = 'include_terminated' in request.form
        headers = {"Accept": "application/json", "Authorization": f"Bearer {token}"}
        
        try:
            projects = get_buyers(base_url, headers)
            if not projects:
                error = "Aucun projet trouvé."
            else:
                for index in range(0, min(11, len(projects))):
                    project = projects[index]
                    buyer = Buyer(project)
                    
                    if not include_terminated and str(buyer.status).strip().lower() == "terminated":
                        continue
                    
                    add_details(base_url, headers, buyer.real_estate_project_id, buyer)
                    
                    contacts_list = project.get("contacts", [])
                    for contact_summary in contacts_list:
                        pp_id = contact_summary.get("physicalPersonId")
                        phone_number, email = None, None
                        if pp_id:
                            contact_url = f"{base_url}/api/contact/contacts/{pp_id}"
                            try:
                                contact_resp = requests.get(contact_url, headers=headers)
                                if contact_resp.status_code == 200:
                                    contact_data = contact_resp.json()
                                    phone_number = contact_data.get("phoneNumber")
                                    email = contact_data.get("email")
                                    save_to_debug_file("contact_detail", contact_data)
                            except requests.exceptions.RequestException:
                                pass
                        
                        buyer.add_contact_info(contact_summary, phone_number, email)
                    
                    buyers_list.append(buyer)
        except requests.exceptions.RequestException as e:
            error = f"Erreur lors de la communication avec l'API : {e}"

    return render_template_string(
        HTML_TEMPLATE, 
        buyers_list=buyers_list, 
        error=error, 
        token=token, 
        include_terminated=include_terminated, 
        debug_active=debug_mode
    )

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)