# -*- coding: utf-8 -*-

# from odoo16.odoo import models, fields, api
from odoo import models, fields, api


class VietNamRegions(models.Model):
  _name = 'vitech.vietnam.regions'
  _description = 'Vitech vietnam Regions'
  _sql_constraints = [
    ('region_code_unique', 'unique(code)',
     "Region Code can not dupplicate")
  ]
  code = fields.Char(index=True)
  name = fields.Char()
