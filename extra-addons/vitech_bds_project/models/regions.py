# -*- coding: utf-8 -*-

# from odoo16.odoo import models, fields, api
from odoo import models, fields, api


class VietNamRegions(models.Model):
  _inherit = 'vitech.vietnam.regions'

  # code = fields.Char(index=True)
  # name = fields.Char()
  count_unit = fields.Integer(compute='_compute_count_unit')
  project_ids = fields.One2many('vitech.real.estate.project', 'region_id')

  @api.depends()
  def _compute_count_unit(self):
    for record in self:
      units = self.env['vitech.real.estate.project'].search([('region_id', '=', record.id)])
      if units:
        record.count_unit = len(units)
      else:
        record.count_unit = 0


  def button_get_view_province(self):
    return{
        'name': ('Provines'),
        'type': 'ir.actions.act_window',
        'res_model': 'vitech.vietnam.provinces',
        # 'view_mode': 'tree',
        'views': [(self.env.ref('vitech_bds_project.vitech_vietnam_provinces_tree_view').id, 'list')],
        'domain': [('region_id', '=', self.id),('project_ids','!=',False)],
    }

