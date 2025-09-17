# -*- coding: utf-8 -*-

# from odoo16.odoo import models, fields, api
from odoo import models, fields, api


class VietNamProvinces(models.Model):
  _inherit = 'vitech.vietnam.provinces'

  # code = fields.Char(index=True)
  # name = fields.Char()
  # region_id = fields.Many2one(
  #   comodel_name='vitech.vietnam.regions',
  #   string='Region',
  #   index=True)

  count_unit = fields.Integer(compute='_compute_count_unit')
  project_ids = fields.One2many('vitech.real.estate.project', 'province_id')

  @api.depends()
  def _compute_count_unit(self):
    for record in self:
      units = self.env['vitech.real.estate.project'].search([('province_id', '=', record.id)])
      if units:
        record.count_unit = len(units)
      else:
        record.count_unit = 0