# -*- coding: utf-8 -*-
from odoo import Command, models
from odoo.exceptions import UserError


class EstateProperty(models.Model):
  _inherit = 'estate.property'

  def action_set_property_sold(self):
    for rec in self:
      company_id = (
          rec.company_id.id
          if 'company_id' in rec._fields and rec.company_id
          else self.env.company.id
      )
      journal = self.env['account.journal'].search(
          [
              ('type', '=', 'sale'),
              ('company_id', '=', company_id),
          ],
          limit=1,
      )
      if not journal:
        raise UserError('Please configure a Sales journal for the company.')

      if not rec.partner_id:
        raise UserError('Please set a buyer/partner before selling the property.')

      self.env['account.move'].create({
          'partner_id': rec.partner_id.id,
          'move_type': 'out_invoice',
          'journal_id': journal.id,
          'invoice_line_ids': [
              Command.create({
                  'name': f'Commission (6%) on {rec.name}',
                  'quantity': 1,
                  'price_unit': rec.selling_price * 0.06,
              }),
              Command.create({
                  'name': 'Administrative fees',
                  'quantity': 1,
                  'price_unit': 100.0,
              }),
          ],
      })

    return super().action_set_property_sold()