import os
from flask import Flask, render_template_string, request
import requests
from data.buyer import Buyer
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

base_url = os.getenv("BASE_URL")

def get_buyers(base_url, headers):
    projects_url = f"{base_url}/api/buyer_project/projects?archived=0&project_status=1&project_status=5"
    response = requests.get(projects_url, headers=headers)
    response.raise_for_status()
    return response.json()

def add_contact(base_url, headers, id, buyer: Buyer):
    phone_number = None
    email = None
    if id:
        contact_url = f"{base_url}/api/contact/contacts/{id}"
        try:
            contact_resp = requests.get(contact_url, headers=headers)
            if contact_resp.status_code == 200:
                contact_data = contact_resp.json()
                phone_number = contact_data.get("phoneNumber")
                email = contact_data.get("email")
        except requests.exceptions.RequestException:
            pass
    buyer.add_contact(phone_number, email)

def add_details(base_url, headers, id, buyer: Buyer):
    detail_url = f"{base_url}/api/buyer_project/projects/{id}"
    try:
        detail_resp = requests.get(detail_url, headers=headers)
        if detail_resp.status_code == 200:
            detail_data = detail_resp.json()
            buyer.add_details(detail_data)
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
        button { background-color: #3498db; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; margin-top: 10px; font-size: 15px; }
        button:hover { background-color: #2980b9; }
        
        /* Styles pour le loader / animation */
        #loading { display: none; text-align: center; margin-top: 20px; }
        .spinner {
            border: 6px solid #f3f3f3;
            border-top: 6px solid #3498db;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-top: 20px; }
        th, td { border: 1px solid #e0e0e0; padding: 12px; text-align: left; font-size: 13px; }
        th { background-color: #3498db; color: white; }
        tr:nth-child(even) { background-color: #f9f9f9; }
        .error { color: #c0392b; background-color: #fadbd8; border: 1px solid #f5b7b1; padding: 12px; border-radius: 4px; margin-bottom: 20px; }
    </style>
</head>
<body>
    <h1>Interface de consultation - Acquéreurs</h1>
    
    <!-- Ajout de l'événement onsubmit pour afficher le loader -->
    <form method="POST" onsubmit="showLoading()">
        <label for="token"><strong>Token Playiad</strong></label><br><br>
        <textarea name="token" id="token" required placeholder="Collez votre token ici..." onfocus="this.value=''()">{{ token|default('') }}</textarea><br>
        <button type="submit" id="submit-btn">Lancer les requêtes et afficher le tableau</button>
    </form>

    <!-- Bloc d'animation de chargement -->
    <div id="loading">
        <div class="spinner"></div>
        <p><strong>Requêtes en cours auprès de l'API, veuillez patienter...</strong></p>
    </div>

    {% if error %}
        <div class="error"><strong>Erreur :</strong> {{ error }}</div>
    {% endif %}

    {% if buyers_list %}
        <h2>Résultats (3 premiers projets)</h2>
        <table>
            <thead>
                <tr>
                    <th>Prénom</th>
                    <th>Nom</th>
                    <th>Téléphone</th>
                    <th>Email</th>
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
                <tr>
                    <td>{{ buyer.first_name }}</td>
                    <td>{{ buyer.last_name }}</td>
                    <td>{{ buyer.phone_number or '' }}</td>
                    <td>{{ buyer.email or '' }}</td>
                    <td>{{ buyer.property_types_str }}</td>
                    <td>{{ buyer.locations_str }}</td>
                    <td>{{ buyer.max_budget }}</td>
                    <td>{{ buyer.min_area }}</td>
                    <td>{{ buyer.min_number_of_bedrooms }}</td>
                    <td>{{ buyer.min_number_of_rooms }}</td>
                    <td>{{ buyer.personal_notes or '' }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    {% endif %}

    <script>
        function showLoading() {
            // Affiche le spinner et désactive le bouton pour éviter les doubles clics
            document.getElementById('loading').style.display = 'block';
            document.getElementById('submit-btn').disabled = true;
            document.getElementById('submit-btn').style.backgroundColor = '#95a5a6';
            document.getElementById('submit-btn').innerText = 'Chargement en cours...';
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

    if request.method == "POST":
        token = request.form.get("token", "").strip()
        headers = {"Accept": "application/json", "Authorization": f"Bearer {token}"}
        
        try:
            projects = get_buyers(base_url, headers)
            if not projects:
                error = "Aucun projet trouvé."
            else:
                for index in range(0, min(11, len(projects))):
                    project = projects[index]
                    buyer = Buyer(project)
                    add_contact(base_url, headers, buyer.physical_person_id, buyer)
                    add_details(base_url, headers, buyer.real_estate_project_id, buyer)
                    buyers_list.append(buyer)
        except requests.exceptions.RequestException as e:
            error = f"Erreur lors de la communication avec l'API : {e}"

    return render_template_string(HTML_TEMPLATE, buyers_list=buyers_list, error=error, token=token)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)