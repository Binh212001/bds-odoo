# -*- coding: utf-8 -*-

from odoo import models, fields, api


class VietNamDistricts(models.Model):
    _inherit = 'vitech.vietnam.districts'

    # code = fields.Char(index=True)
    # name = fields.Char()
    # province_id = fields.Many2one(
    #     comodel_name='vitech.vietnam.provinces',
    #     string='Province',
    #     index=True)
    count_unit = fields.Integer(compute='_compute_count_unit')
    project_ids = fields.One2many('vitech.real.estate.project','district_id')

    @api.depends()
    def _compute_count_unit(self):
        for record in self:
            units = self.env['vitech.real.estate.project'].search([('district_id', '=', record.id)])
            if units:
                record.count_unit = len(units)
            else:
                record.count_unit = 0


