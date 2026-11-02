from typing import List, Dict, Any

class Buyer:
  def __init__(self, project: List[Dict[str, Any]]):
    self.real_estate_project_id = project.get("realEstateProjectId")

    contacts_list = project.get("contacts", [])
    self.first_name = None
    self.last_name = None
    if contacts_list:
      first_contact = contacts_list[0]
      self.first_name = first_contact.get("firstname")
      self.last_name = first_contact.get("lastname") or first_contact.get("usageName")

    self.phone_number = None
    self.email = None
    self.physical_person_id = None

    self.min_area = project.get("minArea", "")
    self.min_number_of_bedrooms = project.get("minNumberOfBedrooms", "")
    self.min_number_of_rooms = project.get("minNumberOfRooms", "")
    self.max_budget = project.get("maxBudget", "")
    locations = project.get("locations", [])
    self.locations_str = (", ".join(locations)
          if isinstance(locations, list)
          else str(locations)
      )
    self.property_types_str = ""
    self.personal_notes = ""

    contacts_list = project.get("contacts", [])

    if contacts_list:
      first_contact = contacts_list[0]
      self.first_name = first_contact.get("firstname")
      self.last_name = first_contact.get("lastname") or first_contact.get("usageName")
      self.physical_person_id = first_contact.get("physicalPersonId")

  def add_contact(self, phone_number, email):
    self.phone_number = phone_number
    self.email = email

  def add_details(self, detail_data):
    self.min_area = detail_data.get("minArea", self.min_area)
    self.min_number_of_bedrooms = detail_data.get("minNumberOfBedrooms", self.min_number_of_bedrooms)
    self.min_number_of_rooms = detail_data.get("minNumberOfRooms", self.min_number_of_rooms)
    self.max_budget = detail_data.get("maxBudget", self.max_budget)
    self.personal_notes = detail_data.get("personalNotes", "")
    property_types = detail_data.get("propertyTypes", [])
    self.property_types_str = (
              ", ".join(property_types)
              if isinstance(property_types, list)
              else str(property_types)
          )
