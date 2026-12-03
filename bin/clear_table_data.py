from sqlalchemy import delete
from sqlalchemy.orm import Session

from db.main import engine
from db import models


def main():
    with Session(engine) as session:
        session.execute(delete(models.MenuItemIngredientAssociation))
        session.execute(delete(models.Ingredient))
        session.execute(delete(models.MenuItemVariant))
        session.execute(delete(models.MenuItem))
        session.execute(delete(models.Location))
        session.execute(delete(models.ServiceCoffeeAssociation))
        session.execute(delete(models.Service))
        session.execute(delete(models.CoffeeComponent))
        session.execute(delete(models.RoastedCoffeeTag))
        session.execute(delete(models.RoastedCoffee))
        session.execute(delete(models.GreenCoffeeTag))
        session.execute(delete(models.GreenCoffee))
        session.execute(delete(models.Roaster))
        session.execute(delete(models.Identity))

        session.commit()


if __name__ == "__main__":
    main()
