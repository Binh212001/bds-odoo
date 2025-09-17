from odoo import fields, models, api


class RealEstateShoppingCarts(models.Model):
    # _name = 'vitech.real.estate.shopping.carts'
    _inherit = ["res.users"]
    _description = 'Giỏ hàng'

    unit_ids = fields.One2many('vitech.real.estate.cart.list','cart_id', string='Unites')
    total_amount = fields.Float(string='Amount', compute='_compute_total_amount')
    select_all_cart = fields.Boolean(string='Select All')

    @api.depends('unit_ids')
    def _compute_total_amount(self):
        for cart in self:
            if cart.unit_ids:
                for unit in cart.unit_ids:
                    if unit.is_select and cart.state != 'purchased':
                        cart.total_amount += unit.price

                    else:
                        cart.total_amount += 0

    @api.onchange('select_all_cart')
    def _onchange_select_all_cart(self):
        for cart in self:
            if cart.select_all_cart:
                if cart.unit_ids:
                    for unit in cart.unit_ids:
                        unit.is_select = True
            else:
                if cart.unit_ids:
                    for unit in cart.unit_ids:
                        unit.is_select = False
        # self._compute_total_amount()





    # def lock_unit(self):
    #     for unit in self.unit_ids:
    #         if unit.state





