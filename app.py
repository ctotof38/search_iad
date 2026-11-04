#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import json
from datetime import datetime
from flask import Flask, render_template, request
import requests
from data.buyer import Buyer
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

base_url = os.getenv("BASE_URL")
debug_mode = os.getenv("DEBUG_MODE", "false").lower() == "true"
max_elem = int(os.getenv("MAX_ELEM", 11))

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

def get_all_buyers(base_url, headers, items=25):
    """
    Récupère toutes les pages de projets en utilisant le format application/ld+json
    et en parcourant les liens de pagination Hydra (hydra:member, hydra:next).
    """
    all_projects = []
    # On force l'en-tête Accept à application/ld+json pour ce parcours paginé
    ld_headers = headers.copy()
    ld_headers["Accept"] = "application/ld+json"
    
    current_page = 1
    
    while True:
        projects_url = f"{base_url}/api/buyer_project/projects?archived=0&project_status=1&project_status=5&page={current_page}&itemsPerPage={items}"
        response = requests.get(projects_url, headers=ld_headers)
        response.raise_for_status()
        data = response.json()
        
        save_to_debug_file(f"projects_list_page_{current_page}", data)
        
        # Extraction des projets sous hydra:member
        members = data.get("hydra:member", [])
        if not members:
            break
            
        all_projects.extend(members)
        
        # Gestion de la pagination via hydra:view
        view = data.get("hydra:view")
        next_page = None
        
        if view and "hydra:next" in view:
            # Exemple de hydra:next : "/api/buyer_project/projects?archived=0&itemsPerPage=25&project_status=5&page=2"
            next_url = view["hydra:next"]
            # On peut extraire le paramètre page de l'URL ou incrémenter simplement
            current_page += 1
        else:
            # S'il n'y a plus de page suivante, on arrête la boucle
            break
            
        # Sécurité optionnelle si le mode debug limite le nombre d'éléments globaux
        if debug_mode and len(all_projects) >= max_elem:
            break
            
    return all_projects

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

@app.route("/", methods=["GET", "POST"])
def index():
    buyers_list = []
    error = None
    token = ""
    include_terminated = False

    if request.method == "POST":
        token = request.form.get("token", "").strip()
        include_terminated = 'include_terminated' in request.form
        # Pour les détails ou appels unitaires, on garde le format de base ou adapté
        headers = {"Accept": "application/json", "Authorization": f"Bearer {token}"}
        
        try:
            # Récupération de tous les projets paginés via Hydra
            projects = get_all_buyers(base_url, headers)
            if not projects:
                error = "Aucun projet trouvé."
            else:
                projects_to_process = projects[:max_elem] if debug_mode else projects

                for project in projects_to_process:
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
                    
                    # Calculating the actual value of “Min Room” (min room or min bedroom + 1)
                    try:
                        r = int(buyer.min_number_of_rooms) if buyer.min_number_of_rooms != "" and buyer.min_number_of_rooms is not None else None
                    except (ValueError, TypeError):
                        r = None
                    try:
                        bd = int(buyer.min_number_of_bedrooms) if buyer.min_number_of_bedrooms != "" and buyer.min_number_of_bedrooms is not None else None
                    except (ValueError, TypeError):
                        bd = None
                    
                    if r is not None:
                        buyer.effective_min_rooms = r
                    elif bd is not None:
                        buyer.effective_min_rooms = bd + 1
                    else:
                        buyer.effective_min_rooms = ""

                    buyers_list.append(buyer)
        except requests.exceptions.RequestException as e:
            error = f"Erreur lors de la communication avec l'API : {e}"

    return render_template(
        "index.html", 
        buyers_list=buyers_list, 
        error=error, 
        token=token, 
        include_terminated=include_terminated, 
        debug_active=debug_mode
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)