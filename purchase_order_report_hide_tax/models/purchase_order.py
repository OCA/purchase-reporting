# Copyright 2025 Moduon Team S.L.
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0)
from odoo import fields, models


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    show_tax_column_in_report = fields.Boolean(
        compute="_compute_show_tax_column_in_report"
    )

    def _compute_show_tax_column_in_report(self):
        self.show_tax_column_in_report = True
        for order in self.filtered("order_line"):
            order_lines = order.order_line.filtered(lambda x: not x.display_type)
            # Can be a recordset if several taxes apply
            first_line_tax_group = next(
                iter(order_lines), order_lines
            ).tax_ids.tax_group_id
            if first_line_tax_group.filtered("show_tax_column_in_purchase_report"):
                continue
            # Mixed group taxes, let's show them for clarity. Every line is compared
            # with the first one: comparing with the union of all groups misses
            # lines whose groups are a subset of the first line's ones.
            order.show_tax_column_in_report = any(
                line.tax_ids.tax_group_id != first_line_tax_group
                for line in order_lines
            )
