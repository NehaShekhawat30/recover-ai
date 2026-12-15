import os
import tempfile
import unittest
from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import models


class DatabaseInitializationTests(unittest.TestCase):
    def test_init_db_preserves_existing_customer_records(self):
        fd, database_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        test_engine = create_engine(f"sqlite:///{database_path}")

        try:
            models.Base.metadata.create_all(test_engine)
            with Session(test_engine) as session:
                session.add(
                    models.Customer(
                        id="customer-existing",
                        name="Existing customer",
                        plan="Pro",
                        customer_type="B2C",
                        contact_prefs="email",
                        timezone="UTC",
                        opted_out=False,
                    )
                )
                session.commit()

            with patch.object(models, "engine", test_engine):
                models.init_db()

            with Session(test_engine) as session:
                customer = session.get(models.Customer, "customer-existing")
                self.assertIsNotNone(customer)
                self.assertEqual(customer.name, "Existing customer")
        finally:
            test_engine.dispose()
            os.unlink(database_path)


if __name__ == "__main__":
    unittest.main()
