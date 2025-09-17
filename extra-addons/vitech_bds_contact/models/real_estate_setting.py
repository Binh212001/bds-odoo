from odoo import models, fields, api
from odoo.exceptions import ValidationError


class RealEstateSettings(models.TransientModel):
  _name = 'res.config.settings'
  _inherit = 'res.config.settings'

  auto_share_contact = fields.Boolean("Tư động chia data cho sale", default=True,
                                      config_parameter="vitech_bds_contact.auto_share_contact")

  def set_values(self):
    super(RealEstateSettings, self).set_values()
    self.env['ir.config_parameter'].sudo().set_param('vitech_bds_contact.auto_share_contact',
                                                     'False' if not self.auto_share_contact else 'True')

  @api.model
  def get_values(self):
    res = super(RealEstateSettings, self).get_values()
    res.update(
      auto_share_contact=True if self.env['ir.config_parameter'].sudo().get_param(
        'vitech_bds_contact.auto_share_contact',
        default='True') == 'True' else False,
    )
    return res
