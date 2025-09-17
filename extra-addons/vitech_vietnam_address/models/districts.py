# -*- coding: utf-8 -*-

# from odoo16.odoo import models, fields, api
from odoo import models, fields


class VietNamDistricts(models.Model):
    _name = 'vitech.vietnam.districts'
    _description = 'Vitech vietnam Disctrics'
    _sql_constraints = [
        ('district_code_unique', 'unique(code)',
         "Disctrict Code can not dupplicate")
    ]
    code = fields.Char(index=True)
    name = fields.Char()
    province_id = fields.Many2one(
        comodel_name='vitech.vietnam.provinces',
        string='Province',
        index=True)
