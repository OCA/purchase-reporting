# Copyright 2026 Quartile (https://www.quartile.co)
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0)

from odoo.fields import Command

from odoo.addons.base.tests.common import BaseCommon


class TestPurchaseOrderReportHideTax(BaseCommon):
    _test_user_groups = (
        "base.group_user",
        "purchase.group_purchase_user",
        "account.group_account_manager",
    )

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.env["product.product"].create({"name": "Test Product"})
        cls.tax_group_10 = cls.env["account.tax.group"].create({"name": "Tax 10%"})
        cls.tax_group_15 = cls.env["account.tax.group"].create({"name": "Tax 15%"})
        cls.tax_10 = cls.env["account.tax"].create(
            {
                "name": "TEST 10%",
                "type_tax_use": "purchase",
                "amount_type": "percent",
                "amount": 10.00,
                "tax_group_id": cls.tax_group_10.id,
            }
        )
        cls.tax_15 = cls.env["account.tax"].create(
            {
                "name": "TEST 15%",
                "type_tax_use": "purchase",
                "amount_type": "percent",
                "amount": 15.00,
                "tax_group_id": cls.tax_group_15.id,
            }
        )

    def _create_po(self, taxes_per_line):
        return self.env["purchase.order"].create(
            {
                "partner_id": self.partner.id,
                "order_line": [
                    Command.create(
                        {
                            "name": self.product.name,
                            "product_id": self.product.id,
                            "product_qty": 1.0,
                            "price_unit": 100.0,
                            "tax_ids": [Command.set(taxes.ids)],
                        }
                    )
                    for taxes in taxes_per_line
                ],
            }
        )

    def test_show_tax_column_in_report(self):
        po = self._create_po([self.tax_10, self.tax_10])
        po._compute_show_tax_column_in_report()
        self.assertFalse(po.show_tax_column_in_report)
        # Mixed tax groups (10% + 15%) -> should show it (True)
        po = self._create_po([self.tax_10, self.tax_15])
        po._compute_show_tax_column_in_report()
        self.assertTrue(po.show_tax_column_in_report)

    def test_show_tax_column_in_report_first_line_has_all_groups(self):
        # The first line uses every group of the order, the second only one
        po = self._create_po([self.tax_10 | self.tax_15, self.tax_10])
        po._compute_show_tax_column_in_report()
        self.assertTrue(po.show_tax_column_in_report)
        # Same lines in reverse order must give the same result
        po = self._create_po([self.tax_10, self.tax_10 | self.tax_15])
        po._compute_show_tax_column_in_report()
        self.assertTrue(po.show_tax_column_in_report)

    def test_show_tax_column_in_report_by_tax_group_setting(self):
        self.tax_group_10.show_tax_column_in_purchase_report = True
        po = self._create_po([self.tax_10, self.tax_10])
        po._compute_show_tax_column_in_report()
        self.assertTrue(po.show_tax_column_in_report)
