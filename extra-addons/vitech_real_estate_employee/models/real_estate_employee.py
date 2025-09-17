# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import AccessDenied, AccessError


class RealEstateEmployee(models.Model):
  _name = 'res.users'
  _inherit = ['res.users']
  _inherits = {'employee.rating': 'related_rating_id'}
  _description = 'real estate employee'
  related_rating_id = fields.Many2one('employee.rating', string='Related Rating', auto_join=True,
                                      index=True, ondelete="restrict", required=True)
  branch_member_id = fields.Many2one(comodel_name='res.company', string='Chi nhánh', default=lambda self: self.env.company, domain=lambda self:[('id','in',self.env.companies.ids)])
  team_id = fields.Many2one('vitech.real.estate.team', string='Team', default=lambda self: self.env.user.team_id)

  @api.model
  def create(self, vals):
    if self._context.get('view_id') == 'action_real_estate_employee':
      vals['groups_id'] = [(4, self.env.ref('vitech_real_estate_core.real_estate_group_sale').id)]
    res = super(RealEstateEmployee, self).create(vals)
    return res

  def write(self, vals):
    if vals.get('team_id') and vals.get('team_id') != self.team_id.id:
      team = self.env['vitech.real.estate.team'].browse(vals['team_id'])
      notification = self.env['vitech.real.estate.notification'].contructor_notification(name='User',
                                                                                         body='Bạn đã thêm vào team: ' + team.name,
                                                                                         model_id=self._name,
                                                                                         view_type='form',
                                                                                         view_ref='base.view_users_form',
                                                                                         date_time=fields.Datetime.now(),
                                                                                         display_name='Thông báo người dùng',
                                                                                         icon_src='/vitech_notification/static/img/employee.svg',
                                                                                         is_muted=False, is_read=False,
                                                                                         is_hide=False,
                                                                                         user_id=self.id,
                                                                                         type_display='user',
                                                                                         record_id=self.id)
      self.env['vitech.real.estate.notification'].create(notification)
    res = super().write(vals)
    return res

  @api.model
  def create_delegate_records(self):
    users = self.env['res.users'].search([('share', '=', False)])  # or use a specific domain to filter users
    for user in users:
      if not user.related_rating_id:
        rating = self.env['employee.rating'].create({})
        user.write({'related_rating_id': rating.id})

  # def read(self, fields=None, load='_classic_read'):
  #   user = self.env.user
  #   if not user.has_group('vitech_real_estate_core.real_estate_group_admin'):
  #     for record in self:
  #       if user not in [record.create_uid, record.user_id, record.director_id]:
  #         raise AccessError("You do not have access to this record.")
  #   return super(RealEstateEmployee, self).read(fields=fields, load=load)

  @api.model
  def search(self, domain, offset=0, limit=None, order=None):
    user = self.env.user
    context = self._context
    team_id = user.team_id.id
    view_id = context.get('view_id')
    if view_id == 'action_real_estate_employee':
      if not user.has_group('vitech_real_estate_core.real_estate_group_sale_director'):
        raise AccessDenied("Bạn không có quyền truy cập")
      domain.append(('share', '=', False))
      if not user.has_group('vitech_real_estate_core.real_estate_group_admin'):
        team_leaded = self.env.user.get_team_id_leaded()
        if team_leaded:
          domain.append(('team_id', '=', team_leaded.id))
        else:
          domain.append(('id', '=', False))

    return super(RealEstateEmployee, self).search(domain, offset, limit, order)

  def read(self, fields=None, load='_classic_read'):
    user = self.env.user
    context = self._context
    team_id = user.team_id.id
    view_id = context.get('view_id')
    if view_id == 'action_real_estate_employee' and self.ids:
      if not user.has_group('vitech_real_estate_core.real_estate_group_sale_director'):
        raise AccessDenied("Bạn không có quyền truy cập")
      if user.has_group('vitech_real_estate_core.real_estate_group_admin'):
        companies = self.env.companies
        if companies:
          # teams = self.env['vitech.real.estate.team'].search([('branch_id','in',companies.ids)])
          # self = self.filtered(lambda p: p.company_id.id in self.env.companies.ids)
          self = self.filtered(lambda p: p.company_id.id in companies.ids and p.has_group(
            'vitech_real_estate_core.real_estate_group_sale') and not p.has_group(
            'vitech_real_estate_core.real_estate_group_sale_director'))
        else:
          raise AccessDenied("Bạn không có quyền truy cập")
      elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director'):
        team_leaded = self.env.user.get_team_id_leaded()
        companies = self.env.companies
        if companies:
          teams = self.env['vitech.real.estate.team'].search([('branch_id','in',companies.ids)])
          self = self.filtered(lambda p: p.team_id.id in teams.ids)
        if team_leaded:
          if team_leaded.id != user.team_id.id:
            raise AccessError("Bạn không có quyền truy cập vào bản ghi này")
          self = self.filtered(lambda p: p.team_id.id == user.team_id.id)
        else:
          self = self.filtered(lambda p: False)
      else:
          raise AccessDenied("Bạn không có quyền truy cập")

    return super(RealEstateEmployee, self).read(fields=fields, load=load)

  @api.model
  def _read_group(self, domain, groupby=(), aggregates=(), having=(), offset=0, limit=None, order=None):
    user = self.env.user
    context = self._context
    team_id = user.team_id.id
    view_id = context.get('view_id')
    if view_id == 'action_real_estate_employee':
      if not user.has_group('vitech_real_estate_core.real_estate_group_sale_director'):
        raise AccessDenied("Bạn không có quyền truy cập")
      # domain.append(('share', '=', False))
      if user.has_group('vitech_real_estate_core.real_estate_group_sale_director'):
        companies = self.env.companies
        if companies:
          self = self.filtered(lambda p: p.company_id.id in companies.ids)
          domain.append(('company_id', 'in', companies.ids))
          domain.append(('team_id', '!=', None))
        else:
          domain.append(('id', '=', False))
    return super(RealEstateEmployee, self)._read_group(domain=domain, groupby=groupby, aggregates=aggregates, having=having,
                                               offset=offset, limit=limit, order=order)

  def get_average_rating(self):
    return self.average
