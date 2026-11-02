import re
from typing import List, Dict, Any

class Buyer:
  def __init__(self, project: Dict[str, Any]):
    self.real_estate_project_id = project.get("realEstateProjectId")
    self.contacts = []

    self.min_area = project.get("minArea", "")
    self.min_number_of_bedrooms = project.get("minNumberOfBedrooms", "")
    self.min_number_of_rooms = project.get("minNumberOfRooms", "")
    self.max_budget = project.get("maxBudget", "")
    self.status = project.get("status", "")
    
    # Nettoyage des localisations et suppression des doublons
    raw_locations = project.get("locations", [])
    cleaned_locations = []
    seen_locations = set()
    
    if isinstance(raw_locations, list):
      for loc in raw_locations:
        # 1. Supprime le mot "France"
        loc_clean = loc.replace("France", "")
        # 2. Supprime le code postal à 5 chiffres au début
        loc_clean = re.sub(r'^\d{5}\b', '', loc_clean)
        # 3. Nettoie les espaces, virgules ou tirets superflus
        loc_clean = loc_clean.strip(" ,-")
        
        if not loc_clean:
          loc_clean = loc
          
        # Ajout uniquement si la localisation nettoyée n'a pas déjà été traitée
        if loc_clean not in seen_locations:
          seen_locations.add(loc_clean)
          cleaned_locations.append(loc_clean)
          
      self.locations_str = ", ".join(cleaned_locations)
    else:
      loc_str = str(raw_locations).replace("France", "")
      loc_str = re.sub(r'^\d{5}\b', '', loc_str).strip(" ,-")
      self.locations_str = loc_str if loc_str else str(raw_locations)

    self.property_types_str = ""
    self.personal_notes = ""

  def add_contact_info(self, contact_data, phone_number, email):
    self.contacts.append({
        "first_name": contact_data.get("firstname"),
        "last_name": contact_data.get("lastname") or contact_data.get("usageName"),
        "phone_number": phone_number,
        "email": email,
        "physical_person_id": contact_data.get("physicalPersonId")
    })

  def add_details(self, detail_data):
    self.min_area = detail_data.get("minArea", self.min_area)
    self.min_number_of_bedrooms = detail_data.get("minNumberOfBedrooms", self.min_number_of_bedrooms)
    self.min_number_of_rooms = detail_data.get("minNumberOfRooms", self.min_number_of_rooms)
    self.max_budget = detail_data.get("maxBudget", self.max_budget)
    self.personal_notes = detail_data.get("personalNotes", "")
    
    property_types = detail_data.get("propertyTypes", [])
    translations = {
        "apartment": "appartement",
        "house": "maison"
    }
    
    if isinstance(property_types, list):
      translated_types = [
          translations.get(str(pt).strip().lower(), pt) 
          for pt in property_types
      ]
      self.property_types_str = ", ".join(translated_types)
    else:
      pt_str = str(property_types).strip()
      self.property_types_str = translations.get(pt_str.lower(), pt_str)