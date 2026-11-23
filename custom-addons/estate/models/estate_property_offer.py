from odoo import fields, models, api
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError, ValidationError

class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"
    _order = 'price desc'

    price = fields.Float()
    status = fields.Selection([
        ('accepted', 'Accepted'),
        ('refused', 'Refused')
        ], copy=False)
    partner_id = fields.Many2one('res.partner',string="Buyer", required=True)
    property_id = fields.Many2one('estate.property',onDelete="cascade", required=True)

    validity = fields.Integer(string="Validity (days)")
    date_deadline = fields.Date(compute="_compute_date_deadline", inverse="_inverse_date_deadline", string="Deadline")
    # property_type_id = fields.Many2one('estate.property.offer', string="Property Type")

    property_type_id = fields.Many2one(related="property_id.property_type_id", string="Property Type", store=True)

    _sql_constraints = [
        ('check_offer_price', 'CHECK(price >= 0)', 'The offer price of property must be positive.'),
    ]
    
    @api.depends('create_date', 'validity')
    def _compute_date_deadline(self):
        for rec in self:
            start_date = rec.create_date.date() if rec.create_date else fields.Date.today()
            rec.date_deadline = start_date + relativedelta(days=rec.validity)

    def _inverse_date_deadline(self):
        for rec in self:
            start_date = rec.create_date.date() if rec.create_date else fields.Date.today()
            if rec.date_deadline:
                delta = rec.date_deadline - start_date
                rec.validity = delta.days
            else:
                rec.validity = 0

    # def action_accept(self):
    #     for offer in self:
    #         if "accepted" in offer.property_id.offer_ids.mapped("status"):
    #             raise UserError("An offer has already been accepted for this property.")
    #         offer.status = 'accepted'
    #         offer.property_id.write({
    #             'state': 'offer_accepted',
    #             'selling_price': offer.price,
    #             'partner_id': offer.partner_id.id,
    #         })
    #     return True

    def action_accept(self):
        for offer in self:
            if "accepted" in offer.property_id.offer_ids.mapped("status"):
                raise UserError("An offer has already been accepted for this property.")
            offer.status = 'accepted'
            offer.property_id.write({
                'state': 'offer_accepted',
                'selling_price': offer.price,
                'partner_id': offer.partner_id.id,  # Works because partner_id is Many2one
            })
        return True

    def action_set_done(self):
        for rec in self:
            print("Action done is run!")

    def action_refuse(self):
        for rec in self:
            rec.status = 'refused'
        return True