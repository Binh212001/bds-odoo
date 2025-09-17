from odoo import fields, models, api, _
from odoo.exceptions import UserError


class RealEstateCartList(models.Model):
    _name = 'vitech.real.estate.cart.list'
    _description = 'Danh sách bảng hàng'

    cart_id = fields.Many2one(comodel_name='res.users', string='Carts', default=lambda self: self.env.user.id)
    unit_id = fields.Many2one(comodel_name='vitech.real.estate.unit', string='Unit')
    unit_name = fields.Char(string='Unit', related='unit_id.name')
    unit_code = fields.Char(string='Unit', related='unit_id.code')
    is_select = fields.Boolean(string='Is selected', default=False)
    price = fields.Monetary(required=True, currency_field='currency_id', string="Giá", related='unit_id.price')
    currency_id = fields.Many2one('res.currency', readonly=True, related='unit_id.currency_id')
    currency_symbol = fields.Char(string='Currency', related="unit_id.symbol")
    state = fields.Selection(related='unit_id.state', string='State')
    icon_src = fields.Char(string='Icon resouce')
    is_muted = fields.Integer(string="Mute")
    is_read = fields.Boolean(string="read", default=True)
    is_hide = fields.Boolean(string="hide")
    user_id = fields.Many2one(comodel_name='res.users', string="User", required=True)

    def request_locking(self):
        if self.unit_id:
            if self.unit_id.state != 'open':
                raise UserError(_('Bảng hàng đã thực hiện lock trước đó, vui lòng kiểm tra lại!'))
            self.unit_id.request_locking()
            return True

    def request_deposit(self):
        if self.unit_id:
            if self.unit_id.state not in ('open', 'locked'):
                raise UserError(_('Bảng hàng đã thực hiện cọc trước đó, vui lòng kiểm tra lại!'))
            self.unit_id.request_deposit()
            return True

    def request_deposit(self):
        if self.unit_id:
            if self.unit_id.state != 'purchased':
                raise UserError(_('Bảng hàng đã thực hiện cọc trước đó, vui lòng kiểm tra lại!'))
            self.unit_id.request_purchase()
            return True

    def get_form_view_action(self, record_ids):
        print(self, record_ids)
        """ Return an action to open the document ``self``. This method is meant
            to be overridden in addons that want to give specific view ids for
            example.

        An optional access_uid holds the user that will access the document
        that could be different from the current user. """
        check_model = self.env['ir.model'].sudo().search([('model','=','vitech.real.estate.unit')])
        if not check_model:
            return False

        record = self.env['vitech.real.estate.unit'].search([('id','=',record_ids)])
        if record:
            view_id = self.env.ref('vitech_bds_project.view_real_estate_unit_form')
            return {
                'name': ('Bảng hàng'),
                'type': 'ir.actions.act_window',
                'res_model': 'vitech.real.estate.unit',
                'view_mode': 'form',
                'views': [(view_id.id, 'form')],
                'res_id': record_ids,
                'domain': [('id', '=', record_ids)],
            }
        else:
            raise UserError('Bản ghi không tồn tại do đã xóa hoặc không tồn tại!')

    @api.model
    def create(self, vals):
        res = super(RealEstateCartList, self).create(vals)
        live_data = {'id': 1, 'name': 'Live Data from Backend'}
        # Send the live data to the frontend using the bus service
        channel = "vitech_cart"
        message = {
            "data": live_data,
            "channel": channel
        }
        self.env["bus.bus"]._sendone(channel, "notification", message)
        return res

    def unlink(self):
        res = super().unlink()
        live_data = {'id': 1, 'name': 'Live Data from Backend'}
        # Send the live data to the frontend using the bus service
        channel = "vitech_cart"
        message = {
            "data": live_data,
            "channel": channel
        }
        self.env["bus.bus"]._sendone(channel, "notification", message)
        return res

    def get_form_view_action_button(self):
        """ Return an action to open the document ``self``. This method is meant
            to be overridden in addons that want to give specific view ids for
            example.

        An optional access_uid holds the user that will access the document
        that could be different from the current user. """
        check_model = self.env['ir.model'].sudo().search([('model','=','vitech.real.estate.unit')])
        if not check_model:
            return False

        record = self.env['vitech.real.estate.unit'].search([('id','=',self.unit_id.id)])
        if record:
            view_id = self.env.ref('vitech_bds_project.view_real_estate_unit_form')
            return {
                'name': ('Bảng hàng'),
                'type': 'ir.actions.act_window',
                'res_model': 'vitech.real.estate.unit',
                'view_mode': 'form',
                'views': [(view_id.id, 'form')],
                'res_id': self.unit_id.id,
                'domain': [('id', '=', self.unit_id.id)],
            }
        else:
            raise UserError('Bản ghi không tồn tại do đã xóa hoặc không tồn tại!')

