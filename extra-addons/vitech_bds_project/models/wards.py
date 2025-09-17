# -*- coding: utf-8 -*-

# from odoo16.odoo import models, fields, api
from odoo import models, fields, api


class VietNamWards(models.Model):
    _inherit = 'vitech.vietnam.wards'
    # _description = 'Vitech vietnam Wards'
    # _sql_constraints = [
    #     ('ward_code_unique', 'unique(code)',
    #      "Ward Code can not dupplicate")
    # ]
    # code = fields.Char(index=True)
    # name = fields.Char()
    # district_id = fields.Many2one(
    #     comodel_name='vitech.vietnam.districts',
    #     string='District',
    #     index=True)

    count_unit = fields.Integer(compute='_compute_count_unit')
    project_ids = fields.One2many('vitech.real.estate.project', 'ward_id')

    @api.depends()
    def _compute_count_unit(self):
        for record in self:
            units = self.env['vitech.real.estate.project'].search([('ward_id', '=', record.id)])
            if units:
                record.count_unit = len(units)
            else:
                record.count_unit = 0
