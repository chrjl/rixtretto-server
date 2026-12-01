import csv, json
from . import SAMPLE_DATA_DIR


def roaster_data(path):
    result = []
    details_lookup = {}

    with open(path + "roaster-details.json") as jsonfile:
        jsondata = json.load(jsonfile)

    for row in jsondata:
        details_lookup[row["name"]] = row["details"]

    with open(path + "roasters.csv") as csvfile:
        reader = csv.DictReader(csvfile, quoting=csv.QUOTE_NOTNULL)
        for row in reader:
            result.append(
                {
                    "identity": {
                        "name": row["name"],
                        "city": row.get("city", None),
                        "country_id": row.get("country_id", None),
                    },
                    "location": {
                        "city": row.get("city", None),
                        "state": row.get("state", None),
                        "country_id": row.get("country_id", None),
                    },
                    "equipment": (
                        [
                            {
                                "brand": row.get("equipment_brand", None),
                                "model": row.get("equipment_model", None),
                                "capacity": (
                                    float(row["equipment_capacity"])
                                    if row.get("equipment_capacity")
                                    else None
                                ),
                            }
                        ]
                        if row.get("equipment_model")
                        else None
                    ),
                    "details": details_lookup.get(row["name"], {}),
                }
            )

    return result


def sample_roaster_data():
    return roaster_data(SAMPLE_DATA_DIR)


def sample_roaster_identity_objects():
    from db.models import Roaster, Identity, Location

    result = []

    for data in sample_roaster_data():
        identity = Identity(**data["identity"])
        result.append(identity)

        identity.roaster = Roaster()
        identity.locations.append(
            Location(
                type="roastery",
                is_public=False,
                **data["location"],
                details=(
                    {"equipment": data["equipment"]} if data.get("equipment") else {}
                ),
            )
        )

    return result


def sample_roaster_objects():
    return [identity.roaster for identity in sample_roaster_identity_objects()]


if __name__ == "__main__":
    from sqlalchemy.orm import Session
    from db.main import engine

    with Session(engine) as session:
        session.add_all(sample_roaster_objects())
        session.commit()
