# -*- coding: utf-8 -*-
from dataclasses import fields

from odoo import models, fields, api, _
from collections import defaultdict
from odoo.exceptions import AccessDenied, AccessError, ValidationError

ADDRESS_FIELDS = ('home_number', 'ward_id', 'district_id', 'province_id')


class RealEstateProject(models.Model):
  _name = 'vitech.real.estate.project'
  _inherit = ["mail.thread", "mail.activity.mixin"]
  _description = 'Dự án bất động sản'

  name = fields.Char(string='Tên dự án', required=True)
  code = fields.Char(string='Mã dự án', required=True,
                     readonly=True, default=lambda self: _('Mã dự án'))
  type = fields.Selection(selection=[('department', 'Chung cư'),
                                     ('project_house', 'Nhà dự án'),
                                     ('residential_house', 'Nhà thổ cư'),
                                     ], string='Loại hình', required=True,
                          default='department')
  unit_ids = fields.One2many('vitech.real.estate.unit', 'project_id', string="Căn hộ")
  permanent_address = fields.Char('Địa chỉ', compute='_compute_permanent_address')
  region_id = fields.Many2one('vitech.vietnam.regions', related='province_id.region_id', string='Vùng miền', store=True)
  province_id = fields.Many2one('vitech.vietnam.provinces', 'Tỉnh/Thành')
  district_id = fields.Many2one('vitech.vietnam.districts', 'Quận/Huyện',
                                domain="[('province_id', '=?', province_id)]")
  ward_id = fields.Many2one('vitech.vietnam.wards', 'Phường/Xã',
                            domain="[('district_id', '=?', district_id)]")
  home_number = fields.Char(string='Số nhà')

  is_readonly = fields.Boolean(compute='_compute_is_readonly')
  unit_count = fields.Integer(compute='_compute_unit_count', string="Số lượng unit")
  company_id = fields.Many2one(comodel_name='res.company', string='Công ty', default=lambda self: self.env.company)

  favorite_user_ids = fields.Many2many('res.users', 'project_favorite_user_rel', 'project_id', 'user_id')
  is_favorite = fields.Boolean(String='is favorite', compute='_compute_is_favorite', inverse='_inverse_is_favorite', search='_search_is_favorite')

  # setting_locking = fields.Many2one(comodel_name='vitech.real.estate.setting.locking', string="cài đặt cọc căn")
  automatic_unlocking = fields.Boolean("Tư động lock căn và Hủy lock căn", default=True,
                                       config_parameter="vitech_bds_project.automatic_unlocking")
  unlocking_duration = fields.Integer("Thời gian lock căn (phút)", default=15,
                                      config_parameter="vitech_bds_project.unlocking_duration")
  active = fields.Boolean(string="Active", default=True)


  attachment_ids = fields.Many2many(comodel_name='ir.attachment', string="Tệp đính kèm")

  @api.depends_context('uid')
  @api.depends('favorite_user_ids')
  def _compute_is_favorite(self):
    for project in self:
      project.is_favorite = self.env.user in project.favorite_user_ids

  def _inverse_is_favorite(self):
    print(self.is_favorite)
    return

  @api.model
  def _search_is_favorite(self, operator, value):
    if operator not in ['=', '!='] or not isinstance(value, bool):
      raise NotImplementedError(_('Operation not supported'))
    return [('favorite_user_ids', 'in' if (operator == '=') == value else 'not in', self.env.uid)]

  def write(self, vals):
    if 'is_favorite' in vals:
      if vals.pop('is_favorite'):
        commands = [(4, project.id) for project in self]
      else:
        commands = [(3, project.id) for project in self]
      self.env.user.write({
        'favorite_project_ids': commands,
      })

    if not vals:
      return True
    return super().write(vals)

  # @api.depends('code')
  # def _compute_is_favorite(self):
  #   for project in self:
  #     wishlist = self.env['vitech.real.estate.project.favorite'].search([
  #       ('user_id', '=', self.env.user.id),
  #       ('project_id', '=', project.id)
  #     ])
  #     project.is_favorite = bool(wishlist)

  # @api.onchange('is_favorite')
  # def _onchange_is_favorite(self):
  #   wishlist = self.env['vitech.real.estate.project.favorite'].search([
  #     ('user_id', '=', self.env.user.id),
  #     ('project_id', '=', self.id)
  #   ])
  #   if wishlist:
  #     wishlist.unlink()
  #   else:
  #     self.env['vitech.real.estate.project.favorite'].create({
  #       'user_id': self.env.user.id,
  #       'project_id': self.id,
  #     })

  # def toggle_favorite(self):
  #   wishlist = self.env['vitech.real.estate.project.favorite'].search([
  #     ('user_id', '=', self.env.user.id),
  #     ('project_id', '=', self.id)
  #   ])
  #   if wishlist:
  #     wishlist.unlink()
  #   else:
  #     self.env['vitech.real.estate.project.favorite'].create({
  #       'user_id': self.env.user.id,
  #       'project_id': self.id,
  #     })

  def _compute_unit_count(self):
    for record in self:
      record.unit_count = record.unit_ids.search_count([('project_id', '=', record.id)])

  @api.constrains('unlocking_duration')
  def _check_minimum_value(self):
    for record in self:
      if record.unlocking_duration < 1:
        raise ValidationError("Thời gian mở căn tự động phải lớn hơn hoặc bằng 1 phút.")

  def action_open_unit(self):
    return {
      'type': 'ir.actions.act_window',
      'name': 'Danh sách bảng hàng',
      'res_model': 'vitech.real.estate.unit',
      'domain': [('project_id', '=', self.id)],
      'context': {'default_project_id': self.id},
      'view_mode': 'tree,form',
      'target': 'current',
    }

  def _compute_is_readonly(self):
    for record in self:
      record.is_readonly = not self.env.user.has_group('vitech_real_estate_core.real_estate_group_admin')

  @api.model
  def create(self, vals):
    if vals.get('code', _('Mã dự án')) == _('Mã dự án'):
      vals['code'] = self.env['ir.sequence'].next_by_code(
        'vitech.real.estate.project.code') or _('New')
    res = super(RealEstateProject, self).create(vals)
    if res.attachment_ids:
      res.attachment_ids.write({'res_model': self._name, 'res_id': res.id})
    notification = self.env['vitech.real.estate.notification'].contructor_notification(name='Project',
                                                                                       body='Đã tạo dự án: ' + res.code,
                                                                                       model_id=res._name,
                                                                                       view_type='form',
                                                                                       view_ref='vitech_bds_project.view_real_estate_project_form',
                                                                                       date_time=res.create_date,
                                                                                       display_name='Thông báo Dự án',
                                                                                       icon_src='/vitech_notification/static/img/project.svg',
                                                                                       is_muted=False, is_read=False,
                                                                                       is_hide=False,
                                                                                       user_id=self.env.user.id,
                                                                                       type_display='project',
                                                                                       record_id=res.id)
    self.env['vitech.real.estate.notification'].create(notification)
    return res

  @api.depends('home_number', 'ward_id', 'district_id', 'province_id')
  def _compute_permanent_address(self):
    for record in self:
      record.permanent_address = record._display_address()

  @api.onchange('province_id')
  def _onchange_province_id(self):
    if self.province_id and self.province_id != self.district_id.province_id:
      self.district_id = False
      self.ward_id = False

  @api.onchange('district_id')
  def _onchange_district_id(self):
    if self.district_id and self.district_id != self.ward_id.district_id:
      self.ward_id = False
    if self.district_id.province_id:
      self.province_id = self.district_id.province_id

  @api.onchange('ward_id')
  def _onchange_ward_id(self):
    if self.ward_id.district_id:
      self.district_id = self.ward_id.district_id

  def _prepare_display_address(self):
    # get the information that will be injected into the display format
    # get the address format
    address_format = self._get_address_format()
    args = defaultdict(str, {
      'home_number': self.home_number or '',
      'ward_name': (self.ward_id.name or ''),
      'district_name': self.district_id.name or '',
      'province_name': self.province_id.name or '',
    })
    for field in ADDRESS_FIELDS:
      args[field] = getattr(self, field) or ''
    return address_format, args

  @api.model
  def _get_address_format(self):
    return f"%(home_number)s\n%(ward_name)s{', ' if self.ward_id.name else ''} %(district_name)s \n%(province_name)s"

  def _display_address(self):

    address_format, args = self._prepare_display_address()
    return address_format % args

  def read(self, fields=None, load='_classic_read'):
    user = self.env.user
    context = self._context
    view_id = context.get('view_id')
    if view_id == 'action_real_estate_project':
      if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        raise AccessDenied("Bạn không có quyền truy cập")
      if user.has_group('vitech_real_estate_core.real_estate_group_admin'):
        companies = self.env.companies
        if companies:
          self = self.filtered(lambda p: p.company_id.id in companies.ids)
          # self = self.env['res.users'].search([('team_id', 'in', teams.ids)])
        else:
          raise AccessDenied("Bạn không có quyền truy cập")
      elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group('vitech_real_estate_core.real_estate_group_sale_director'):
        self = self.filtered(lambda p: p.company_id.id is not False)
      elif user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        companies = self.env.companies
        if companies:
          self = self.filtered(lambda p: p.company_id.id in companies.ids)
        else:
          raise AccessDenied("Bạn không có quyền truy cập")
      else:
        raise AccessDenied("Bạn không có quyền truy cập")

    return super(RealEstateProject, self).read(fields=fields, load=load)

  @api.model
  def _read_group(self, domain, groupby=(), aggregates=(), having=(), offset=0, limit=None, order=None):
    user = self.env.user
    context = self._context
    team_id = user.team_id.id
    view_id = context.get('view_id')
    if view_id == 'action_real_estate_project':
      if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        raise AccessDenied("Bạn không có quyền truy cập")
      # domain.append(('share', '=', False))
      if user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group('vitech_real_estate_core.real_estate_group_sale_director'):
        domain.append(('company_id', '!=', False))
      elif user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
        companies = self.env.companies
        if companies:
          domain.append(('company_id', 'in', companies.ids))
        else:
          domain.append(('id', '=', False))

    return super(RealEstateProject, self)._read_group(domain=domain, groupby=groupby, aggregates=aggregates,
                                                      having=having,
                                                      offset=offset, limit=limit, order=order)
