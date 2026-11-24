from odoo import fields, models, api

class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property Type"
    _order = "name"
    
    name = fields.Char(required=True)
    property_ids = fields.One2many('estate.property', 'property_type_id', string="Properties", ondelete="cascade")
    sequence = fields.Integer(string="Sequence", help="Used to order property type.")
    offer_ids = fields.One2many('estate.property.offer', 'property_type_id', string="Offers")

    offer_count = fields.Integer(string="Offers Count", compute="_compute_offer_count")

    @api.depends('offer_ids')
    def _compute_offer_count(self):
       for rec in self:
           rec.offer_count = len(rec.offer_ids)
    
    
    _sql_constraints = [
        ('unique_property_type', 'UNIQUE(name)', 'The property type name must be unique!')
    ]

    def action_open_offers(self):
        self.ensure_one()
        return {
            "name": "Property Offers",
            "type": "ir.actions.act_window",
            "res_model": "estate.property.offer",
            "view_mode": "tree,form",
            "domain": [("property_type_id", "=", self.id)],
        }