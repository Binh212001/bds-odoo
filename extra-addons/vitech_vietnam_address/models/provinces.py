# -*- coding: utf-8 -*-

# from odoo16.odoo import models, fields, api
from odoo import models, fields, api


class VietNamProvinces(models.Model):
  _name = 'vitech.vietnam.provinces'
  _description = 'Vitech vietnam Province'
  _sql_constraints = [
    ('province_code_unique', 'unique(code)',
     "Province Code can not dupplicate")
  ]
  code = fields.Char(index=True)
  name = fields.Char()
  region_id = fields.Many2one(
    comodel_name='vitech.vietnam.regions',
    string='Region',
    index=True)
