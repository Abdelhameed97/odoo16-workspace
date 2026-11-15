from odoo import fields, models

class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Property Type"
    _order = "name"
    
    name = fields.Char(required=True)
    property_ids = fields.One2many('estate.property', 'property_type_id', string="Properties", ondelete="cascade")
    sequence = fields.Integer(string="Sequence", help="Used to order property type.")
    
    _sql_constraints = [
        ('unique_property_type', 'UNIQUE(name)', 'The property type name must be unique!')
    ]
