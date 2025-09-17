from odoo import models, fields


class RealEstateSettings(models.TransientModel):
  _name = 'res.config.settings'
  _inherit = 'res.config.settings'

  hotline = fields.Char('HotLine', config_parameter='vitech_real_estate_core.hotline', default='')

  def get_hotline(self):
    hotline_number = self.env['ir.config_parameter'].sudo().get_param('vitech_real_estate_core.hotline')
    return hotline_number
