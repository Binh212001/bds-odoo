# -*- coding: utf-8 -*-

from odoo import models, fields, api, _, exceptions
from odoo.exceptions import ValidationError, AccessError


class ShareCustomerWizard(models.TransientModel):
  _name = 'share.customer.wizard'
  _description = 'Chuyển cho giám đốc Sale'

  partner_ids = fields.Many2many('res.partner', string='Khách hàng',
                                 default=lambda self: self.env['res.partner'].search(
                                   [('id', 'in', self.env.context.get('active_ids'))]).ids
                                 ,domain=lambda self: self._get_partner_ids_domain()
                                 )

  user_id = fields.Many2one('res.users', string='Giám đốc Sale',
                            domain=lambda self: self._get_default_sale_domain())

  @api.model
  def _get_default_sale_domain(self):
    domain = [('share', '=', False),
              ('id', 'in', self.env.ref("vitech_real_estate_core.real_estate_group_sale_director").users.ids),
              ('id', 'not in', self.env.ref("vitech_real_estate_core.real_estate_group_admin").users.ids),
              ('company_id','in',self.env.companies.ids)]
    return domain

  @api.model
  def _get_partner_ids_domain(self):
      partner = self.env['res.partner'].search([('id','!=',False)]).filtered(lambda r: self.env['res.partner']._filter_owner(r))
      domain = [('calc_user_id', '=', False),('id','in',partner.ids),
                ('company_id', 'in', self.env.companies.ids)]
      return domain

  def action_share_customers(self):
    print(self.partner_ids)
    for wizard in self:
      for partner in wizard.partner_ids:
        if partner.user_id:
          raise AccessError("Khách hàng đã được phân bổ cho Sale, không thể phân bổ cho giám đốc")
        partner.director_id = self.user_id
        notification = self.env['vitech.real.estate.notification'].contructor_notification(name='Contact',
                                                                                           body='Khách hàng ' + partner.full_name + " đã được chuyển cho giám đốc "+ self.user_id.name +"!",
                                                                                           model_id=partner._name,
                                                                                           view_type='form',
                                                                                           view_ref='base.view_partner_form',
                                                                                           date_time=fields.Datetime.now(),
                                                                                           display_name='Thông báo khách hàng',
                                                                                           icon_src='/vitech_notification/static/img/contact.svg',
                                                                                           is_muted=False,
                                                                                           is_read=False,
                                                                                           is_hide=False,
                                                                                           user_id=self.env.user.id,
                                                                                           type_display='contact',
                                                                                           record_id=partner.id)
        self.env['vitech.real.estate.notification'].create(notification)
# class ResPartnerState(models.Model):
#     _name = 'res.partner.state'
#     _description = 'Partner State'
#
#     name = fields.Char(string='State Name', required=True)


# class ResPartnerInheritPermission(models.Model):
#   _name = 'res.partner'
#   _inherit = 'res.partner'

# states_id = fields.Many2one('res.partner.state', string='State')

# @api.model
# def search(self, args=None, offset=0, limit=None, order=None, count=False):
#   user_id = self.env.user.id
#   # is_admin = self.env.user.has_group('base.group_system')
#   # if not is_admin:
#   domain = ['|', ('create_uid', '=', user_id), ('shared_with_user_ids', 'in', user_id)]
#
#   if args:
#     args = args + domain
#   else:
#     args = domain
#
#   return super(ResPartnerInheritPermission, self).search(args=args, offset=offset, limit=limit, order=order,
#                                                          count=count)

# def write(self, vals):
#     if not self.env.user.has_group('vitech_bds_contact.group_user_sale'):
#         # Kiểm tra xem người dùng không thuộc nhóm A
#         if 'status' in vals:
#             raise ValueError("You are not allowed to modify status.")
#     return super(ResPartnerInheritPermission, self).write(vals)
