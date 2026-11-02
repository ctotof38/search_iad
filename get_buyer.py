#!/usr/bin/env python

import argparse
import csv
import sys
import requests

class Buyer:
  def __init__(self, project):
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


def get_buyers(base_url, headers):
  projects_url = f"{base_url}/api/buyer_project/projects?archived=0&project_status=1&project_status=5"

  try:
    response = requests.get(projects_url, headers=headers)
    response.raise_for_status()
    projects = response.json()
  except requests.exceptions.RequestException as e:
    print(f"Erreur lors de la récupération des projets: {e}", file=sys.stderr)
    sys.exit(1)

  if not projects:
    print("Aucun projet trouvé.", file=sys.stderr)
    sys.exit(0)
  return projects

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
    except requests.exceptions.RequestException as e:
      print(
          f"Attention: Impossible de récupérer le contact {id}:"
          f" {e}",
          file=sys.stderr,
      )
  buyer.add_contact(phone_number, email)

def add_details(base_url, headers, id, buyer: Buyer):
  detail_url = (
      f"{base_url}/api/buyer_project/projects/{id}"
  )

  try:
    detail_resp = requests.get(detail_url, headers=headers)
    if detail_resp.status_code == 200:
      detail_data = detail_resp.json()
      buyer.add_details(detail_data)

  except requests.exceptions.RequestException as e:
    print(
        f"Attention: Impossible de récupérer le détail du projet"
        f" {id}: {e}",
        file=sys.stderr,
    )



def main():
  parser = argparse.ArgumentParser(
      description=(
          "Export du premier projet immobilier acheteur au format CSV"
      )
  )
  parser.add_argument(
      "--token", required=True, help="Token Bearer pour l'authentification"
  )
  parser.add_argument(
      "--base-url",
      default="https://api.playiad.com",
      help="URL de base du serveur API (ex: https://mon-serveur.com)",
  )
  args = parser.parse_args()

  headers = {"Accept": "application/json", "Authorization": f"Bearer {args.token}"}

  projects = get_buyers(args.base_url, headers)

  # all projects
  # for project in projects:

  # only some projects
  for index in range(0,3):
    project = projects[index]
    buyer = Buyer(project)

    add_contact(args.base_url, headers, buyer.physical_person_id, buyer)

    add_details(args.base_url, headers, buyer.real_estate_project_id, buyer)

    fieldnames = [
        "firstName",
        "lastName",
        "phoneNumber",
        "email",
        "propertyTypes",
        "locations",
        "maxBudget",
        "minArea",
        "minNumberOfBedrooms",
        "minNumberOfRooms",
        "personalNotes",
    ]

    row = {
        "firstName": buyer.first_name,
        "lastName": buyer.last_name,
        "phoneNumber": buyer.phone_number,
        "email": buyer.email,
        "propertyTypes": buyer.property_types_str,
        "locations": buyer.locations_str,
        "maxBudget": buyer.max_budget,
        "minArea": buyer.min_area,
        "minNumberOfBedrooms": buyer.min_number_of_bedrooms,
        "minNumberOfRooms": buyer.min_number_of_rooms,
        "personalNotes": buyer.personal_notes,
    }

    writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerow(row)


if __name__ == "__main__":
  main()
