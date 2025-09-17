# -*- coding: utf-8 -*-

from odoo import models, fields, api, _, exceptions
from odoo.exceptions import ValidationError, AccessError


class ShareCustomerWizard(models.TransientModel):
  _name = 'share.customer.wizard'
  _description = 'Share Customer Wizard'

  partner_ids = fields.Many2many('res.partner', string='Customers to Share',
                                 domain=lambda self: self._get_default_partner_domain())

  user_id = fields.Many2one('res.users', string='Share With User',
                            domain=lambda self: self._get_default_sale_domain())

  @api.model
  def _get_default_sale_domain(self):
    return [('share', '=', False),
            ('id', 'in', self.env.ref("vitech_real_estate_core.real_estate_group_sale").users.ids),
            (('id', 'not in', self.env.ref("vitech_real_estate_core.real_estate_group_admin").users.ids))]

  @api.model
  def _get_default_partner_domain(self):
    if not self.env.user.has_group('vitech_real_estate_core.real_estate_group_admin'):
      return [('create_uid', '=', self.env.user.id)]
    return []

  def action_share_customers(self):
    current_user = self.env.user
    target_user = self.user_id

    group_maketing = self.env.ref('vitech_real_estate_core.group_user_maketing')
    group_sale_director = self.env.ref('vitech_real_estate_core.group_user_sale_director')
    group_sale = self.env.ref('vitech_real_estate_core.group_user_sale')

    customer_ids = self.env['res.partner'].search([('create_uid', '=', current_user.id)])

    for customer in customer_ids:
      if (current_user in group_maketing.users and target_user in group_sale_director.users) or \
          (current_user in group_sale_director.users and target_user in group_sale.users):
        customer.write({
          'shared_with_user_ids': [(4, target_user.id)]
        })
      else:
        raise ValidationError("Bạn không thể chia sẻ khách hàng này với người dùng đã chọn.")


# class ResPartnerState(models.Model):
#     _name = 'res.partner.state'
#     _description = 'Partner State'
#
#     name = fields.Char(string='State Name', required=True)


class ResPartnerInheritPermission(models.Model):
  _inherit = 'res.partner'

  shared_with_user_ids = fields.Many2many(
    'res.users', string='Shared With Users')

  user_id = fields.Many2one('res.users', string='User', default=lambda self: self.env.user, readonly=True)

  @api.model
  def create(self, vals):
    if 'user_id' not in vals:
      vals['user_id'] = self.env.user.id
    return super(ResPartnerInheritPermission, self).create(vals)

  status = fields.Selection([
    ('new', 'New'),
    ('not_finalized', 'Chưa chốt'),
    ('finalized', 'Đã chốt'),
  ], string='Status', default='new')

  priority_contact_bds = fields.Selection([
    ('0', 'Very Low'),
    ('1', 'Low'),
    ('2', 'Normal'),
    ('3', 'High'),
    ('4', 'Very High'),
    ('5', 'Highest')
  ], string='Priority', default='1')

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
