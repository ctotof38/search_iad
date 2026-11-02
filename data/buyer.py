from typing import List, Dict, Any

class Buyer:
  def __init__(self, project: Dict[str, Any]):
    self.real_estate_project_id = project.get("realEstateProjectId")
    self.contacts = []  # Liste pour stocker tous les contacts du projet

    self.min_area = project.get("minArea", "")
    self.min_number_of_bedrooms = project.get("minNumberOfBedrooms", "")
    self.min_number_of_rooms = project.get("minNumberOfRooms", "")
    self.max_budget = project.get("maxBudget", "")
    self.status = project.get("status", "")
    
    locations = project.get("locations", [])
    self.locations_str = (
        ", ".join(locations)
        if isinstance(locations, list)
        else str(locations)
    )
    self.property_types_str = ""
    self.personal_notes = ""

  def add_contact_info(self, contact_data, phone_number, email):
    """Ajoute un contact complet à la liste des contacts du projet."""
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
    
    # Dictionnaire de traduction (vous pourrez en ajouter d'autres ici facilement)
    translations = {
        "apartment": "appartement",
        "house": "maison"
    }
    
    if isinstance(property_types, list):
      # On parcourt la liste, on traduit si la clé existe (en minuscules pour éviter les soucis de casse), sinon on garde l'original
      translated_types = [
          translations.get(str(pt).strip().lower(), pt) 
          for pt in property_types
      ]
      self.property_types_str = ", ".join(translated_types)
    else:
      pt_str = str(property_types).strip()
      self.property_types_str = translations.get(pt_str.lower(), pt_str)