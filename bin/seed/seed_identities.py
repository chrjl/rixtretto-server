import csv
from . import SAMPLE_DATA_DIR
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from db import queries
from db.models import Identity, Location, Roaster, Service, ServiceCoffeeAssociation
from db.utilities import normalized_text


def location_data(path):
    locations: dict[str, list[dict]] = {"roasters": [], "service": []}

    with open(path + "locations.csv") as csvfile:
        reader = csv.DictReader(csvfile, quoting=csv.QUOTE_NOTNULL)

        for row in reader:
            location = {
                "name": row["location_name"],
                "type": row["type"],
                "address": row["address"],
                "address_detail": row["address_detail"],
                "neighborhood": row["neighborhood"],
                "city": row["city"],
                "state": row["state"],
                "country_id": row["country_id"],
                "date_opened": (
                    datetime.fromisoformat(row["date_opened"])
                    if row.get("date_opened")
                    else None
                ),
                "date_closed": (
                    datetime.fromisoformat(row["date_closed"])
                    if row.get("date_closed")
                    else None
                ),
            }

            if row["type"] == "roastery":
                locations["roasters"].append(
                    {"name": row["identity_name"], "location": location}
                )
            else:
                locations["service"].append(
                    {"name": row["identity_name"], "location": location}
                )

    return locations


def service_coffee_association_data(path):
    service_coffee_associations = []

    with open(path + "service-coffee-associations.csv") as csvfile:
        reader = csv.DictReader(csvfile, quoting=csv.QUOTE_NOTNULL)

        for row in reader:
            service_coffee_associations.append(
                {
                    "service_name": row["service_name"],
                    "roasted_coffee_name": row["roasted_coffee_name"],
                    "date_added": row.get("date_added"),
                    "date_removed": row.get("date_removed"),
                }
            )

    return service_coffee_associations


def sample_service_coffee_association_object_lookup(
    engine,
) -> dict[str, list[ServiceCoffeeAssociation]]:
    data = service_coffee_association_data(SAMPLE_DATA_DIR)
    lookup: dict[str, list[ServiceCoffeeAssociation]] = {}

    for row in data:
        service_name = row["service_name"]

        if service_name not in lookup:
            lookup[service_name] = []

        roasted_coffee_name = row["roasted_coffee_name"]

        with Session(engine) as session:
            roasted_coffee_id = session.scalar(
                queries.RoastedCoffee()
                .filter_by_name({"starts_with": roasted_coffee_name})
                .select(["id"])
            )

        lookup[service_name].append(
            ServiceCoffeeAssociation(
                roasted_coffee_id=roasted_coffee_id,
                date_added=(
                    datetime.fromisoformat(row["date_added"])
                    if row.get("date_added") is not None
                    else None
                ),
                date_removed=(
                    datetime.fromisoformat(row["date_removed"])
                    if row.get("date_removed") is not None
                    else None
                ),
            )
        )

    return lookup


def sample_identity_objects(engine) -> list[Identity]:
    locations = location_data(SAMPLE_DATA_DIR)
    identity_objs: dict[str, Identity] = {}

    for roaster in locations["roasters"]:
        identity = identity_objs.get(roaster["name"])

        if not identity:
            with Session(engine) as session:
                identity = session.scalar(
                    select(Identity)
                    .where(Identity.normalized_name == normalized_text(roaster["name"]))
                    .options(
                        joinedload(Identity.locations),
                        joinedload(Identity.roaster),
                        joinedload(Identity.service),
                    )
                ) or Identity(name=roaster["name"], country_id="US")

            identity_objs[roaster["name"]] = identity

        if not identity.roaster:
            identity.roaster = Roaster()

        identity.locations.append(Location(**roaster["location"]))

    for service in locations["service"]:
        identity = identity_objs.get(service["name"])

        if not identity:
            with Session(engine) as session:
                identity = session.scalar(
                    select(Identity)
                    .where(Identity.normalized_name == normalized_text(service["name"]))
                    .options(
                        joinedload(Identity.locations),
                        joinedload(Identity.roaster),
                        joinedload(Identity.service),
                    )
                ) or Identity(name=service["name"], country_id="US")

            identity_objs[service["name"]] = identity

        if not identity.service:
            identity.service = Service()

        identity.locations.append(Location(**service["location"]))

    for (
        service_name,
        coffee_associations,
    ) in sample_service_coffee_association_object_lookup(engine).items():
        identity = identity_objs.get(service_name)

        if not identity:
            with Session(engine) as session:
                identity = session.scalar(
                    select(Identity)
                    .where(Identity.normalized_name == normalized_text(service_name))
                    .options(
                        joinedload(Identity.locations),
                        joinedload(Identity.roaster),
                        joinedload(Identity.service),
                    )
                ) or Identity(name=service_name, country_id="US")

                identity_objs[service_name] = identity

        if not identity.service:
            identity.service = Service()

        identity.service.coffee_associations.extend(coffee_associations)

    return [*identity_objs.values()]


def sample_location_objects(engine):
    identities = sample_identity_objects(engine)
    return [location for identity in identities for location in identity.locations]


def sample_service_objects(engine) -> list[Service]:
    locations = location_data(SAMPLE_DATA_DIR)
    identities = sample_identity_objects(engine)

    service_objs = set()

    for service in locations["service"]:
        service_name = service["name"]
        service_objs.add(
            identity.service for identity in identities if identity.name == service_name
        )

    return [*service_objs]


if __name__ == "__main__":
    from sqlalchemy.orm import Session
    from db.main import engine

    identities = sample_identity_objects(engine)

    with Session(engine) as session:
        session.add_all(identities)
        session.commit()
