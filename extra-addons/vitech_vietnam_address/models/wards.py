# -*- coding: utf-8 -*-

# from odoo16.odoo import models, fields, api
from odoo import models, fields, api


class VietNamWards(models.Model):
    _name = 'vitech.vietnam.wards'
    _description = 'Vitech vietnam Wards'
    _sql_constraints = [
        ('ward_code_unique', 'unique(code)',
         "Ward Code can not dupplicate")
    ]
    code = fields.Char(index=True)
    name = fields.Char()
    district_id = fields.Many2one(
        comodel_name='vitech.vietnam.districts',
        string='District',
        index=True)
