from odoo import models, fields, api
from dateutil.relativedelta import relativedelta
from odoo.exceptions import ValidationError, UserError
from odoo.tools.float_utils import float_compare, float_is_zero

class EstateProperty(models.Model):
    _name = 'estate.property'
    _description = 'Estate Property'
    _order = 'id desc'
    
    name = fields.Char(required=True, string="Title")
    description = fields.Text(string="Description")
    postcode = fields.Char()
    date_availability = fields.Date(
        default= lambda self: fields.Date.today() + relativedelta(months=3) ,
        copy=False,
        string="Available From")
    expected_price = fields.Float(required=True)
    selling_price = fields.Float(readonly=True, copy=False)
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer(string="Living Area (sqm)")
    facades = fields.Integer(string="Facades")
    garage = fields.Boolean(string="Garage")  

    garden = fields.Boolean(string="Garden")
    garden_area = fields.Integer()
    garden_orientation = fields.Selection([
        ("north", "North"),
        ("south", "South"),
        ("east", "East"),
        ("west", "West")])    
    active = fields.Boolean(default=True)

    #New, Offer Received, Offer Accepted, Sold and Canceled. It must be required,
    state = fields.Selection([
        ('new', 'New'),
        ('offer_received', 'Offer Received'),
        ('offer_accepted', 'Offer Accepted'),
        ('sold', "Sold"),
        ('canceled', 'Canceled')
    ],string="Status", required=True, copy=False, default="new")

    total_area = fields.Integer(compute="_compute_total_area", string="Total Area (sqm)")
    best_price = fields.Float(compute="_compute_best_price", string="Best Price")

    property_type_id = fields.Many2one("estate.property.type", string="Property Type")
    property_tag_ids = fields.Many2many("estate.property.tag", string="Property Tags")
    offer_ids = fields.One2many('estate.property.offer', 'property_id', string="Property Offers")
    
    user_id = fields.Many2one('res.users', default=lambda self: self.env.user, string="Salesperson")
    partner_id = fields.Many2one('res.partner', string="Buyer", copy=False)

    _sql_constraints = [
        ('check_expected_price', 'CHECK(expected_price >= 0)',
         'The expected price of a property must be positive.'),
        ('check_selling_price', 'CHECK(selling_price >= 0)',
         'The selling price of a property must be positive.'),
    ]

    # @api.constrains('selling_price','expected_price')
    # def _check_selling_price(self):
    #     for property in self:
    #         # skip the validation error if selling price is 0.0
    #         if float_is_zero(property.selling_price, precision_rounding=0.01):
    #             # check the selling price is lower than 90%
    #             if float_compare(property.selling_price, property.expected_price * 0.90, percision_rounding= 0.01) < 0:
    #                 raise ValidationError('The selling price cannot be lower than 90% of the expected price!')
          
    @api.constrains('selling_price', 'expected_price')
    def _check_selling_price(self):
        for prop in self:
            # Skip check if selling_price is zero (no offer validated yet)
            if not float_is_zero(prop.selling_price, precision_rounding=0.01):
                # Compare selling_price with 90% (0.9) of expected_price
                if float_compare(prop.selling_price, prop.expected_price * 0.9, precision_rounding=0.01) < 0:
                    raise ValidationError("The selling price cannot be lower than 90% of the expected price!")

                
    @api.depends('living_area', 'garden_area')
    def _compute_total_area(self):
        for rec in self:
            rec.total_area = rec.living_area + rec.garden_area

    
    @api.depends('offer_ids.price')
    def _compute_best_price(self):
        for rec in self:
            if rec.offer_ids:
                rec.best_price = max(rec.offer_ids.mapped('price'))
            else:
                rec.best_price = 0.0

    @api.onchange('garden', 'garden_area', 'garden_orientation')
    def _onchange_garden_value(self):
        for rec in self:
            if rec.garden:
                rec.garden_area = 10
                rec.garden_orientation = 'north'
            else:
                rec.garden_area = 0            

    def action_set_property_sold(self):
        for rec in self:
            if rec.state == 'canceled':
                raise UserError("A canceled property cannot be sold!") 
            else:
                rec.state = 'sold'
        return True

    def action_set_property_cancel(self):
        for rec in self:
            if rec.state == 'sold':
                raise UserError("A sold property cannot be canceled!")
            else:
                rec.state = 'canceled'
        return True

    @api.ondelete(at_uninstall=False)
    def _unlink_if_new_or_canceled(self):
        # Pre-unlink logic
        for rec in self:
            if rec.state not in ('new', 'canceled'):
                raise UserError(f"You can't delete the proberty, because its state is {rec.state}.")
