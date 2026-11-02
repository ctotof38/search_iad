#!/usr/bin/env python

import argparse
import csv
import sys
import requests
from data.buyer import Buyer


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
