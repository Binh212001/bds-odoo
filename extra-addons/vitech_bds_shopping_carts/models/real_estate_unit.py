from odoo import fields, models, api


class RealEstateUnit(models.Model):
    _inherit = 'vitech.real.estate.unit'
    _description = 'Description'

    cart_ids = fields.One2many('vitech.real.estate.cart.list','unit_id', string='Cart List')
    is_in_cart = fields.Boolean(string='Is In Cart List', compute='_compute_is_in_cast_list')

    @api.depends('cart_ids')
    def _compute_is_in_cast_list(self):
        for record in self:
            in_cart = record.env['vitech.real.estate.cart.list'].search([('cart_id','=',record.env.user.id),('unit_id','=',record.id)])
            record.is_in_cart = len(in_cart) > 0

    def add_unit_to_carts(self):
        if self.id:
            self.env['vitech.real.estate.cart.list'].create({
                'cart_id':self.env.user.id,
                'unit_id': self.id,
                'user_id': self.env.user.id,
            })



