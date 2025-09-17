# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, AccessDenied


class RealEstateInvoice(models.Model):
  _name = 'vitech.real.estate.invoice'
  _inherit = ["mail.thread"]
  _description = 'Vitech Real Estate Invoice'
  _rec_name = 'code'
  code = fields.Char(string='Mã hóa đơn', required=True,
                     readonly=True, default=lambda self: _('Mã hóa đơn'))
  unit_id = fields.Many2one('vitech.real.estate.unit', required=True, string='Bảng hàng')
  unit_code = fields.Char(related='unit_id.code', readonly=True, string="Mã bảng hàng")
  unit_name = fields.Char(related='unit_id.name', readonly=True, string="Tên bảng hàng")
  unit_building = fields.Char(related='unit_id.building', readonly=True, string='Toà nhà')
  project_id = fields.Many2one('vitech.real.estate.project', readonly=True, related='unit_id.project_id',
                               string="Dự án", store=True)
  customer_id = fields.Many2one('res.partner', required=True, domain=lambda self:self._customer_ids_domain(), string='Khách hàng ')
  currency_id = fields.Many2one('res.currency', readonly=True, compute='_get_company_currency')
  price = fields.Monetary(required=True, currency_field='currency_id', string="Giá", compute='_compute_price',
                          inverse='_inverse_price',
                          store=True)
  state = fields.Selection(selection=[('pending', 'Chờ duyệt'),
                                      ('approved', 'Đã duyệt'),
                                      ('rejected', 'Từ chối'),
                                      ], string='Trạng thái', default='pending')
  attachment_ids = fields.One2many('ir.attachment', 'res_id', string="Tệp đính kèm")
  approved_by = fields.Many2one('res.users', )
  company_id = fields.Many2one(comodel_name='res.company', related='unit_id.company_id', string='Công ty')
  active = fields.Boolean(string="Active", default=True)
  lock_count = fields.Integer(related='unit_id.lock_count', string="Số Lock")
  deposit_count = fields.Integer(related='unit_id.deposit_count', string="Số lượng cọc")
  invoice_count = fields.Integer(related='unit_id.invoice_count', string="Số hóa đơn")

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

  def _get_company_currency(self):
    for partner in self:
      partner.currency_id = self.sudo().env.ref('base.main_company').currency_id

  @api.depends('unit_id')
  def _compute_price(self):
    for rec in self:
      if not rec.price:
        rec.price = rec.unit_id.price
      rec.price = rec.price

  def _inverse_price(self):
    pass

  @api.model
  def create(self, vals):
    if vals.get('code', _('Mã hóa đơn')) == _('Mã hóa đơn'):
      vals['code'] = self.env['ir.sequence'].next_by_code('vitech.real.estate.invoice.code') or _('Mã hóa đơn')
    res = super(RealEstateInvoice, self).create(vals)
    if not res.attachment_ids:
      res.attachment_ids.write({'res_model': self._name, 'res_id': res.id})
    if res.unit_id.state in ['locking_request', 'locked']:
      create_lock_by = set(res.unit_id.lock_ids.filtered(lambda l: l.state in ('pending', 'approved')).customer_id)
      print(list(create_lock_by)[0])
      print(res.customer_id)
      if res.customer_id != list(create_lock_by)[0]:
        raise ValidationError("Unit đã có yêu cầu lock bởi khách hàng khác.")
    if res.unit_id.sudo().state in ['deposit_request', 'deposited']:
      create_deposit_by = set(res.unit_id.deposit_ids.filtered(lambda l: l.state in ('pending', 'approved')).customer_id)
      if res.customer_id != list(create_deposit_by)[0]:
        raise ValidationError("unit đã có yêu cầu cọc từ khách hàng khác.")
    if res.unit_id.sudo().state in ['locking_request']:
      raise ValidationError("unit đang chờ duyệt lock!")
    if res.unit_id.sudo().state in ['deposit_request']:
      raise ValidationError("unit đang chờ duyệt Cọc!")
    if res.unit_id.sudo().state in ['purchased']:
      raise ValidationError("unit đã được bán.")
    if res.unit_id.sudo().state in ['purchased', 'request_purchase']:
      raise ValidationError("unit đã được bán.")
    res.unit_id.sudo().write({'state': "request_purchase"})
    for lock in res.sudo().unit_id.lock_ids:
      lock.write({'expired_time': False})
    notification_users = set()
    notification_users.add(self.env.user.id)
    notification_users.update(self.env['res.users'].get_list_user_admin().ids)
    for user_id in notification_users:
        notification_user = self.env['vitech.real.estate.notification'].contructor_notification(name='Unit',
                                                                                       body='Đã tạo Hóa đơn ' + res.unit_code + ": " + res.code,
                                                                                       model_id=self._name,
                                                                                       view_type='form',
                                                                                       view_ref='vitech_bds_project.view_real_estate_invoice_form',
                                                                                       date_time=res.create_date,
                                                                                       display_name='Thông báo Hóa đơn',
                                                                                       icon_src='/vitech_notification/static/img/department.svg',
                                                                                       is_muted=False, is_read=False,
                                                                                       is_hide=False,
                                                                                       user_id=user_id,
                                                                                       type_display='unit',
                                                                                       record_id=res.id)
        self.env['vitech.real.estate.notification'].create(notification_user)
    return res

  def approve(self):
    for invoice in self:
      invoice.unit_id.sudo().state = 'purchased'
      invoice.approved_by = self.env.user
      invoice.state = 'approved'
      notification = self.env['vitech.real.estate.notification'].contructor_notification(name='Unit',
                                                                                         body='Đã duyệt Hóa đơn ' + invoice.unit_code + ": " + invoice.code,
                                                                                         model_id=invoice._name,
                                                                                         view_type='form',
                                                                                         view_ref='vitech_bds_project.view_real_estate_invoice_form',
                                                                                         date_time=fields.Datetime.now(),
                                                                                         display_name='Thông báo Hóa đơn',
                                                                                         icon_src='/vitech_notification/static/img/department.svg',
                                                                                         is_muted=False, is_read=False,
                                                                                         is_hide=False,
                                                                                         user_id=invoice.create_uid.id,
                                                                                         type_display='unit',
                                                                                         record_id=invoice.id)
      self.env['vitech.real.estate.notification'].create(notification)

  def reject(self):
    for invoice in self:
      locking = self.env['vitech.real.estate.locking'].search_count([('unit_id', '=', invoice.unit_id.id), ('state', '=', 'approved')])
      deposit = self.env['vitech.real.estate.deposit'].search_count([('unit_id', '=', invoice.unit_id.id), ('state', '=', 'approved')])
      deposit_pending = self.env['vitech.real.estate.deposit'].search_count([('unit_id', '=', invoice.unit_id.id), ('state', '=', 'pending')])
      if deposit !=0:
        invoice.unit_id.sudo().state = 'deposited'
      elif deposit_pending != 0:
        invoice.unit_id.sudo().state = 'deposit_request'
      elif locking != 0:
        invoice.unit_id.sudo().state = 'locked'
      invoice.approved_by = self.env.user
      invoice.state = 'rejected'
      notification = self.env['vitech.real.estate.notification'].contructor_notification(name='Unit',
                                                                                         body='Từ chối duyệt Hóa đơn ' + invoice.unit_code + ": " + invoice.code,
                                                                                         model_id=invoice._name,
                                                                                         view_type='form',
                                                                                         view_ref='vitech_bds_project.view_real_estate_invoice_form',
                                                                                         date_time=fields.Datetime.now(),
                                                                                         display_name='Thông báo Hóa đơn',
                                                                                         icon_src='/vitech_notification/static/img/department.svg',
                                                                                         is_muted=False, is_read=False,
                                                                                         is_hide=False,
                                                                                         user_id=invoice.create_uid.id,
                                                                                         type_display='unit',
                                                                                         record_id=invoice.id)
      self.env['vitech.real.estate.notification'].create(notification)

  def read(self, fields=None, load='_classic_read'):
    user = self.env.user
    context = self._context
    view_id = context.get('view_id')
    if view_id == 'action_real_estate_invoice':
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

    return super(RealEstateInvoice, self).read(fields=fields, load=load)

  @api.model
  def _read_group(self, domain, groupby=(), aggregates=(), having=(), offset=0, limit=None, order=None):
    user = self.env.user
    context = self._context
    team_id = user.team_id.id
    view_id = context.get('view_id')
    if view_id == 'action_real_estate_invoice':
      if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        raise AccessDenied("Bạn không có quyền truy cập")
      # domain.append(('share', '=', False))
      if user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        companies = self.env.companies
        if companies:
          domain.append(('company_id', 'in', companies.ids))
        else:
          domain.append(('id', '=', False))

    return super(RealEstateInvoice, self)._read_group(domain=domain, groupby=groupby, aggregates=aggregates,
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
      'domain': [('unit_id', '=',self.unit_id.id)],
      'context': {'default_unit_id': self.unit_id.id},
      'view_mode': 'tree,form',
      'target': 'current',
    }
  def action_open_invoice(self):
    return {
      'type': 'ir.actions.act_window',
      'name': 'Hóa đơn',
      'res_model': 'vitech.real.estate.invoice',
      'domain': [('unit_id', '=',self.unit_id.id)],
      'context': {'default_unit_id':self.unit_id.id},
      'view_mode': 'tree,form',
      'target': 'current',
    }
