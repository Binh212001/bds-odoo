# -*- coding: utf-8 -*-

from dateutil.relativedelta import relativedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, AccessDenied
from odoo.fields import Datetime


class RealEstateLocking(models.Model):
  _name = 'vitech.real.estate.locking'
  _inherit = ["mail.thread", "mail.activity.mixin"]
  _description = 'Lock căn '
  _rec_name = 'code'
  code = fields.Char(string='Mã lock căn', required=True,
                     readonly=True, default=lambda self: _('Mã lock căn'))
  unit_id = fields.Many2one('vitech.real.estate.unit', required=True, string='Unit')
  attachment_ids = fields.Many2many('ir.attachment', related="unit_id.attachment_ids")
  currency_id = fields.Many2one('res.currency', related="unit_id.currency_id" )
  price = fields.Monetary(related="unit_id.price",currency_field="currency_id", string="Giá")
  unit_code = fields.Char(related='unit_id.code', readonly=True, string="Mã Unit")
  unit_name = fields.Char(related='unit_id.name', readonly=True, string="Tên Unit")
  unit_building = fields.Char(related='unit_id.building', readonly=True, string='Toà nhà')
  project_id = fields.Many2one('vitech.real.estate.project', readonly=True, related='unit_id.project_id',
                               string="Dự án")

  customer_id = fields.Many2one('res.partner', required=True, domain=lambda self: self._customer_ids_domain(),
                                string='Khách hàng')
  state = fields.Selection(selection=[('pending', 'Chờ duyệt'),
                                      ('approved', 'Đã duyệt'),
                                      ('rejected', 'Từ chối'),
                                      ('expired', 'Đã hết hạn'),
                                      ], string='Trạng thái', default='pending')
  approved_by = fields.Many2one('res.users', )
  active = fields.Boolean(default=True)
  expired_time = fields.Datetime("Thời gian hết hạn lock căn", readonly=True, required=False, )
  company_id = fields.Many2one(comodel_name='res.company', related='project_id.company_id', string='Công ty')
  lock_count = fields.Integer(related='unit_id.lock_count', string="Số Lock")
  deposit_count = fields.Integer(related='unit_id.deposit_count', string="Số lượng cọc")
  invoice_count = fields.Integer(related='unit_id.invoice_count', string="Số hóa đơn")

  # setting_locking = fields.Many2one(comodel_name='vitech.real.estate.setting.locking')

  # def read(self, fields=None, load='_classic_read'):
  #   user = self.env.user
  #   # raise AccessError("You do not have access to this record.")
  #   if len(self) == 1:
  #     if not user.has_group('vitech_real_estate_core.real_estate_group_admin'):
  #
  #       if user.id not in [self.create_uid, self.user_id, self.director_id, user.id]:
  #         raise AccessError("You do not have access to this record.")
  #   else:
  #     self = self.filtered(
  #       lambda r: self._filter_owner(r)
  #     )
  #
  #   user = self.env.user
  #   context = self._context
  #   view_id = context.get('view_id')
  #   if view_id == 'contacts.action_contacts' and self.ids:
  #     if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
  #       raise AccessDenied("Bạn không có quyền truy cập")
  #     if user.has_group('vitech_real_estate_core.real_estate_group_admin'):
  #       companies = self.env.companies
  #       if companies:
  #         self = self.filtered(lambda p: p.company_id.id in companies.ids)
  #         # self = self.env['res.users'].search([('team_id', 'in', teams.ids)])
  #       else:
  #         raise AccessDenied("Bạn không có quyền truy cập")
  #     elif user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
  #       companies = self.env.companies
  #       if companies:
  #         self = self.filtered(lambda p: (p.company_id.id in companies.ids))
  #       else:
  #         raise AccessDenied("Bạn không có quyền truy cập")
  #     else:
  #       raise AccessDenied("Bạn không có quyền truy cập")
  #   result = super(ResPartner, self).read(fields=fields, load=load)
  #
  #   return result
  @api.model
  def _customer_ids_domain(self):
    # print(self.env.user)
    user = self.env.user
    domain = [('user_ids', '=', False), ('is_company', '=', False)]
    if not user.has_group('vitech_real_estate_core.real_estate_group_admin'):
      # result = result and (record.create_uid == user or record.user_id == user or record.director_id == user)
      domain += ['|', '|', ('create_uid', '=', user.id), ('user_id', '=', user.id), ('director_id', '=', user.id), ]
    if user.has_group('vitech_real_estate_core.real_estate_group_admin'):
      companies = self.env.user.company_ids
      domain.append(('company_id', 'in', companies.ids))
      # self = self.env['res.users'].search([('team_id', 'in', teams.ids)])
    elif user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
      companies = self.env.user.company_id
      domain.append(('company_id', 'in', companies.ids))
    return domain

  def _check_number_unit_locking_sale(self):
    number_locking_setting = int(
      self.env['ir.config_parameter'].sudo().get_param('vitech_bds_project.number_unit_locking', default=5))
    user = self.env.user
    number_locking = len(
      self.env['vitech.real.estate.locking'].search([('create_uid', '=', user.id), ('state', '=', 'pending')]))
    if number_locking >= number_locking_setting:
      raise ValidationError(
        "Số lượng căn có thể lock đã tới giới hạn, bạn phải duyệt căn đang lock hoặc chờ lock hết hạn!")

  @api.model
  def create(self, vals):
    if vals.get('code', _('Mã lock căn')) == _('Mã lock căn'):
      vals['code'] = self.env['ir.sequence'].next_by_code(
        'vitech.real.estate.locking.code') or _('New')
    # self._set_expired_time(vals)
    self._check_number_unit_locking_sale()
    res = super(RealEstateLocking, self).create(vals)
    self._set_expired_time(res)
    deposit = res.unit_id.deposit_ids.filtered(lambda d: d.state in ('pending','approved'))
    if deposit:
      raise ValidationError("unit đã có yêu cầu cọc căn không được tạo thêm lock.")
    if res.unit_id.state in ['locking_request']:
      raise ValidationError("unit đã có yêu cầu lock.")
    if res.unit_id.state in ['locked']:
      raise ValidationError("unit đã được lock")
    if res.expired_time:
      res.unit_id.write({'state': "locked"})
      res.state = 'pending'
    else:
      res.unit_id.write({'state': "locking_request"})
    notification_users = set()
    notification_users.add(self.env.user.id)
    notification_users.update(self.env['res.users'].get_list_user_admin().ids)
    for user_id in notification_users:
      notification_user = self.env['vitech.real.estate.notification'] \
        .contructor_notification(name='Unit',
                                 body='Đã tạo lock căn ' + res.unit_code + ": " + res.code,
                                 model_id=self._name,
                                 view_type='form',
                                 view_ref='vitech_bds_project.view_real_estate_locking_form',
                                 date_time=res.create_date,
                                 display_name='Thông báo Lock Căn',
                                 icon_src='/vitech_notification/static/img/department.svg',
                                 is_muted=False,
                                 is_read=False,
                                 is_hide=False,
                                 user_id=user_id,
                                 type_display='unit',
                                 record_id=res.id)
      self.env['vitech.real.estate.notification'].create(notification_user)
    return res

  def unlink(self):
    # if self.state == 'approved':
    #   raise ValidationError("unit đã được cọc")
    self.unit_id.state = "open"
    super(RealEstateLocking, self).unlink()

  def approve(self):
    for unit in self:
      unit.unit_id.state = 'locked'
      # if not unit.project_id.automatic_unlocking:
      unit.expired_time = Datetime.now() + relativedelta(minutes=unit.project_id.unlocking_duration)
      unit.approved_by = self.env.user
      unit.state = 'approved'
      notification = self.env['vitech.real.estate.notification'] \
        .contructor_notification(name='Unit',
                                 body='Đã duyệt lock căn ' + unit.unit_code + ": " + unit.code,
                                 model_id=self._name,
                                 view_type='form',
                                 view_ref='vitech_bds_project.view_real_estate_locking_form',
                                 date_time=fields.Datetime.now(),
                                 display_name='Thông báo Lock Căn',
                                 icon_src='/vitech_notification/static/img/department.svg',
                                 is_muted=False, is_read=False,
                                 is_hide=False,
                                 user_id=unit.create_uid.id,
                                 type_display='unit',
                                 record_id=unit.id)
      self.env['vitech.real.estate.notification'].create(notification)

  def reject(self):
    for unit in self:
      unit.unit_id.state = 'open'
      unit.approved_by = self.env.user
      unit.state = 'rejected'
      notification = self.env['vitech.real.estate.notification'] \
        .contructor_notification(name='Unit',
                                 body='Từ chối duyệt lock căn ' + unit.unit_code + ": " + unit.code,
                                 model_id=unit._name,
                                 view_type='form',
                                 view_ref='vitech_bds_project.view_real_estate_locking_form',
                                 date_time=fields.Datetime.now(),
                                 display_name='Thông báo Lock Căn',
                                 icon_src='/vitech_notification/static/img/department.svg',
                                 is_muted=False, is_read=False,
                                 is_hide=False,
                                 user_id=unit.create_uid.id,
                                 type_display='unit',
                                 record_id=unit.id)
      self.env['vitech.real.estate.notification'].create(notification)

  # @api.model
  # def _auto_unlock_units(self):
  #   self = self.sudo()
  #   current_time = Datetime.now()
  #   locking_expired = self.search([('expired_time', '!=', False), ('expired_time', '<', current_time)])
  #   print(locking_expired)
  #   for record in locking_expired:
  #     record.unit_id.state = 'open'
  #     record.unlink()

  @api.model
  def _auto_unlock_units(self):
    self = self.sudo()
    current_time = Datetime.now()
    locking_expired = self.search(
      [('expired_time', '!=', False), ('expired_time', '<', current_time), ('state', 'in', ('pending', 'approved'))])
    print(locking_expired)
    for record in locking_expired:
      # if record.state == 'approved' and not record.project_id.automatic_unlocking:
      if record.state == 'approved':
        record.state = 'expired'
        deposit_pending = record.unit_id.deposit_ids.filtered(lambda p: p.state in ('approved'))
        if not deposit_pending:
          record.unit_id.state = 'open'
          notification = self.env['vitech.real.estate.notification'] \
            .contructor_notification(name='Unit',
                                     body='Lock căn sản phẩm ' + record.unit_code + " đã hết hạn!",
                                     model_id=record._name,
                                     view_type='form',
                                     view_ref='vitech_bds_project.view_real_estate_locking_form',
                                     date_time=fields.Datetime.now(),
                                     display_name='Thông báo Lock Căn',
                                     icon_src='/vitech_notification/static/img/department.svg',
                                     is_muted=False,
                                     is_read=False,
                                     is_hide=False,
                                     user_id=record.create_uid.id,
                                     type_display='unit',
                                     record_id=record.id)
          self.env['vitech.real.estate.notification'].create(notification)

      else:
        record.unit_id.state = 'open'
        notification = self.env['vitech.real.estate.notification'] \
          .contructor_notification(name='Unit',
                                   body='Lock căn sản phẩm ' + record.unit_name + " đã hết hạn!",
                                   model_id=record.unit_id._name,
                                   view_type='form',
                                   view_ref='vitech_bds_project.view_real_estate_unit_form',
                                   date_time=fields.Datetime.now(),
                                   display_name='Thông báo Lock Căn',
                                   icon_src='/vitech_notification/static/img/department.svg',
                                   is_muted=False,
                                   is_read=False,
                                   is_hide=False,
                                   user_id=record.create_uid.id,
                                   type_display='unit',
                                   record_id=record.unit_id.id)
        self.env['vitech.real.estate.notification'].create(notification)
        record.unlink()

  # def _set_expired_time(self, vals):
  #   automatic_unlocking = True if self.env['ir.config_parameter'].sudo().get_param(
  #     'vitech_bds_project.automatic_unlocking',
  #     default='True') == 'True' else False
  #   unlocking_duration = self.env['ir.config_parameter'].sudo().get_param(
  #     'vitech_bds_project.unlocking_duration', default=15)
  #   unlocking_duration = int(unlocking_duration)
  #   if automatic_unlocking:
  #     vals['expired_time'] = Datetime.now() + relativedelta(minutes=unlocking_duration)
  #   else:
  #     vals['expired_time'] = False

  def _set_expired_time(self, vals):
    automatic_unlocking = vals.project_id.automatic_unlocking
    unlocking_duration = vals.project_id.unlocking_duration
    unlocking_duration = int(unlocking_duration)
    if automatic_unlocking:
      vals.expired_time = Datetime.now() + relativedelta(minutes=unlocking_duration)
    else:
      vals.expired_time = False

  def read(self, fields=None, load='_classic_read'):
    user = self.env.user
    context = self._context
    view_id = context.get('view_id')
    if view_id == 'action_real_estate_locking':
      if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        raise AccessDenied("Bạn không có quyền truy cập.")
      if user.has_group('vitech_real_estate_core.real_estate_group_admin'):
        companies = self.env.companies
        if companies:
            if self.company_id:
              self = self.filtered(lambda p: p.company_id.id in companies.ids)

          # self = self.env['res.users'].search([('team_id', 'in', teams.ids)])
        else:
          raise AccessDenied("Bạn không có quyền truy cập")
      elif user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        companies = self.env.companies
        if companies:
          self = self.filtered(lambda p: p.company_id.id in companies.ids)
        else:
          raise AccessDenied("Bạn không có quyền truy cập.")
      else:
        raise AccessDenied("Bạn không có quyền truy cập.")
    return super(RealEstateLocking, self).read(fields=fields, load=load)

  @api.model
  def _read_group(self, domain, groupby=(), aggregates=(), having=(), offset=0, limit=None, order=None):
    user = self.env.user
    context = self._context
    team_id = user.team_id.id
    view_id = context.get('view_id')
    if view_id == 'action_real_estate_locking':
      if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        raise AccessDenied("Bạn không có quyền truy cập")
      # domain.append(('share', '=', False))
      if user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        companies = self.env.companies
        if companies:
          domain.append(('company_id', 'in', companies.ids))
        else:
          domain.append(('id', '=', False))

    return super(RealEstateLocking, self)._read_group(domain=domain, groupby=groupby, aggregates=aggregates,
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
