from odoo import fields, models

class EstatePropertyType(models.Model):
    _name = "estate.property.tag"
    _description = "Estate Property Tag"

    name = fields.Char(required=True)

    _sql_constraints = [
        ('unique_property_tag', 'UNIQUE(name)', 'The property tag name must be unique!')
    ]