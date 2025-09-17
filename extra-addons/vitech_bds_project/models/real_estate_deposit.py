# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, AccessDenied
from odoo.fields import Datetime


class RealEstateDeposit(models.Model):
  _name = 'vitech.real.estate.deposit'
  _inherit = ["mail.thread"]
  _description = 'Cọc căn '
  _rec_name = 'code'
  code = fields.Char(string='Mã cọc căn', required=True,
                     readonly=True, default=lambda self: _('Mã cọc căn'))
  unit_id = fields.Many2one('vitech.real.estate.unit', required=True, string='Danh sách bảng hàng')
  unit_code = fields.Char(related='unit_id.code', readonly=True, string="Mã Unit")
  unit_name = fields.Char(related='unit_id.name', readonly=True, string="Tên Unit")
  unit_building = fields.Char(related='unit_id.building', readonly=True, string='Toà nhà')
  project_id = fields.Many2one('vitech.real.estate.project', readonly=True, related='unit_id.project_id',
                               string="Dự án", store=True)
  customer_id = fields.Many2one('res.partner', required=True,
                                domain="[('user_ids', '=', False),('is_company','=',False)]")
  currency_id = fields.Many2one('res.currency', readonly=True, compute='_get_company_currency')
  price = fields.Monetary(required=True, currency_field='currency_id', string="Tiền cọc", related="unit_id.price")
  state = fields.Selection(selection=[('pending', 'Chờ duyệt'),
                                      ('approved', 'Đã duyệt'),
                                      ('rejected', 'Từ chối'),
                                      ], string='Trạng thái', default='pending')
  attachment_ids = fields.Many2many(comodel_name='ir.attachment', string="Tệp đính kèm")
  approved_by = fields.Many2one('res.users', )
  company_id = fields.Many2one(comodel_name='res.company', related='project_id.company_id', string='Công ty')
  active = fields.Boolean(string="Active", default=True)
  lock_count = fields.Integer(related='unit_id.lock_count', string="Số Lock")
  deposit_count = fields.Integer(related='unit_id.deposit_count', string="Số lượng cọc")
  invoice_count = fields.Integer(related='unit_id.invoice_count', string="Số hóa đơn")

  def _get_company_currency(self):
    for partner in self:
      partner.currency_id = self.sudo().env.ref('base.main_company').currency_id

  @api.model
  def create(self, vals):
    print('deposit val: ', vals)
    if vals.get('code', _('Mã cọc căn')) == _('Mã cọc căn'):
      vals['code'] = self.env['ir.sequence'].next_by_code('vitech.real.estate.deposit.code') or _('New')
    res = super(RealEstateDeposit, self).create(vals)
    if not res.attachment_ids:
      res.attachment_ids.write({'res_model': self._name, 'res_id': res.id})
    lock = res.unit_id.lock_ids.filtered(lambda l : l.state == 'pending')
    if lock:
      raise ValidationError("Bạn cần phải duyệt lock căn trước khi tạo mới cọc.")
    if res.unit_id.sudo().state in ['deposit_request']:
      raise ValidationError("unit đã có yêu cầu cọc.")
    if res.unit_id.sudo().state in ['deposited']:
      raise ValidationError("unit đã được cọc.")
    res.unit_id.sudo().write({'state': "deposit_request"})
    # for lock in res.sudo().unit_id.lock_ids:
    #   lock.write({'expired_time': False})
    notification_users = set()
    notification_users.add(self.env.user.id)
    notification_users.update(self.env['res.users'].get_list_user_admin().ids)
    for user_id in notification_users:
        notification_user = self.env['vitech.real.estate.notification'].contructor_notification(name='Unit',
                                                                                       body='Đã tạo Cọc căn ' + res.unit_code + ": " + res.code,
                                                                                       model_id=self._name,
                                                                                       view_type='form',
                                                                                       view_ref='vitech_bds_project.view_real_estate_deposit_form',
                                                                                       date_time=res.create_date,
                                                                                       display_name='Thông báo Cọc căn',
                                                                                       icon_src='/vitech_notification/static/img/department.svg',
                                                                                       is_muted=False, is_read=False,
                                                                                       is_hide=False,
                                                                                       user_id=user_id,
                                                                                       type_display='unit',
                                                                                       record_id=res.id)
        self.env['vitech.real.estate.notification'].create(notification_user)
    return res

  def approve(self):
    for deposit in self:
      locking = deposit.unit_id.lock_ids.filtered(lambda l: l.state == 'approved' and (( l.expired_time and l.expired_time > Datetime.now() ) or not l.expired_time))
      if locking:
        # if not deposit.unit_id.project_id.automatic_unlocking:
          # locking.state = 'approved'
          # locking.expired_time = False
        deposit.unit_id.sudo().state = 'deposited'
        deposit.approved_by = self.env.user
        deposit.state = 'approved'
        notification = self.env['vitech.real.estate.notification'].contructor_notification(name='Unit',
                                                                                           body='Đã duyệt Cọc căn ' + deposit.unit_code + ": " + deposit.code,
                                                                                           model_id= deposit._name,
                                                                                           view_type='form',
                                                                                           view_ref='vitech_bds_project.view_real_estate_deposit_form',
                                                                                           date_time=fields.Datetime.now(),
                                                                                           display_name='Thông báo Cọc căn',
                                                                                           icon_src='/vitech_notification/static/img/department.svg',
                                                                                           is_muted=False,
                                                                                           is_read=False,
                                                                                           is_hide=False,
                                                                                           user_id=deposit.create_uid.id,
                                                                                           type_display='unit',
                                                                                           record_id=deposit.id)
        self.env['vitech.real.estate.notification'].create(notification)
      else:
        raise ValidationError("Không duyệt cọc căn đươc do khóa căn đã hết hạn hoặc chưa tạo lock căn!")

  def reject(self):
    for deposit in self:
      deposit.unit_id.sudo().state = 'locked'
      deposit.approved_by = self.env.user
      deposit.state = 'rejected'
      notification = self.env['vitech.real.estate.notification'].contructor_notification(name='Unit',
                                                                                         body='Từ chối duyệt Cọc căn ' + deposit.unit_code + ": " + deposit.code,
                                                                                         model_id=deposit._name,
                                                                                         view_type='form',
                                                                                         view_ref='vitech_bds_project.view_real_estate_deposit_form',
                                                                                         date_time=fields.Datetime.now(),
                                                                                         display_name='Thông báo Cọc căn',
                                                                                         icon_src='/vitech_notification/static/img/department.svg',
                                                                                         is_muted=False,
                                                                                         is_read=False,
                                                                                         is_hide=False,
                                                                                         user_id=deposit.create_uid.id,
                                                                                         type_display='unit',
                                                                                         record_id=deposit.id)
      self.env['vitech.real.estate.notification'].create(notification)

  def read(self, fields=None, load='_classic_read'):
    user = self.env.user
    context = self._context
    view_id = context.get('view_id')
    if view_id == 'action_real_estate_deposit':
      if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        raise AccessDenied("Bạn không có quyền truy cập")
      if user.has_group('vitech_real_estate_core.real_estate_group_admin'):
        companies = self.env.companies
        if companies:
          self = self.filtered(lambda p: p.company_id.id in companies.ids)
          # self = self.env['res.users'].search([('team_id', 'in', teams.ids)])
        else:
          raise AccessDenied("Bạn không có quyền truy cập")
      elif user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        companies = self.env.companies
        if companies:
          self = self.filtered(lambda p: p.company_id.id in companies.ids)
        else:
          raise AccessDenied("Bạn không có quyền truy cập")
      else:
        raise AccessDenied("Bạn không có quyền truy cập")

    return super(RealEstateDeposit, self).read(fields=fields, load=load)

  @api.model
  def _read_group(self, domain, groupby=(), aggregates=(), having=(), offset=0, limit=None, order=None):
    user = self.env.user
    context = self._context
    team_id = user.team_id.id
    view_id = context.get('view_id')
    if view_id == 'action_real_estate_deposit':
      if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        raise AccessDenied("Bạn không có quyền truy cập")
      # domain.append(('share', '=', False))
      if user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        companies = self.env.companies
        if companies:
          domain.append(('company_id', 'in', companies.ids))
        else:
          domain.append(('id', '=', False))

    return super(RealEstateDeposit, self)._read_group(domain=domain, groupby=groupby, aggregates=aggregates,
                                                      having=having,
                                                      offset=offset, limit=limit, order=order)

  def action_open_lock(self):
    return {
      'type': 'ir.actions.act_window',
      'name': 'Lock',
      'res_model': 'vitech.real.estate.locking',
      'domain': [('unit_id', '=', self.unit_id.id)],
      'context': {'default_unit_id': self.unit_id.id, 'company_ids': self.env.companies.ids},
      'view_mode': 'tree,form',
      'target': 'current',
    }
  def action_open_deposit(self):
    return {
      'type': 'ir.actions.act_window',
      'name': 'Cọc căn',
      'res_model': 'vitech.real.estate.deposit',
      'domain': [('unit_id', '=', self.unit_id.id)],
      'context': {'default_unit_id': self.unit_id.id},
      'view_mode': 'tree,form',
      'target': 'current',
    }
  def action_open_invoice(self):
    return {
      'type': 'ir.actions.act_window',
      'name': 'Hóa đơn',
      'res_model': 'vitech.real.estate.invoice',
      'domain': [('unit_id', '=', self.unit_id.id)],
      'context': {'default_unit_id': self.unit_id.id},
      'view_mode': 'tree,form',
      'target': 'current',
    }
