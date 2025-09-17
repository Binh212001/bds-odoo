from odoo import fields, models, api
from odoo.exceptions import ValidationError


class RealEstateSettingLocking(models.Model):
  _name = 'vitech.real.estate.setting.locking'
  _description = 'vitech real estate setting locking'
  _rec_name = 'unlocking_duration'

  automatic_unlocking = fields.Boolean("Tư động lock căn và Hủy lock căn", default=True,
                                       config_parameter="vitech_bds_project.automatic_unlocking")
  unlocking_duration = fields.Integer("Thời gian lock căn (phút)", default=15,
                                      config_parameter="vitech_bds_project.unlocking_duration")

  # def set_values(self):
  #     super(RealEstateSettingLocking, self).set_values()
  #     self.env['ir.config_parameter'].sudo().set_param('vitech_bds_project.automatic_unlocking',
  #                                                      'False' if not self.automatic_unlocking else 'True')
  #     self.env['ir.config_parameter'].sudo().set_param('vitech_bds_project.unlocking_duration',
  #                                                      self.unlocking_duration)
  #
  #     # Ensure the cron job exists and is properly configured
  #     cron = self.env.ref('vitech_bds_project.ir_cron_auto_unlock_units', raise_if_not_found=False)
  #     if not cron:
  #         # Create the cron job if it does not exist
  #         cron = self.env['ir.cron'].create({
  #             'name': 'Auto Unlock Units',
  #             'model_id': self.env.ref('vitech_bds_project.model_vitech_real_estate_unit').id,
  #             'state': 'code',
  #             'code': 'model._auto_unlock_units()',
  #             'interval_number': 1,
  #             'interval_type': 'minutes',
  #             'numbercall': -1,
  #             'doall': False,
  #             'active': self.automatic_unlocking,
  #         })
  #     else:
  #         # Update the cron job's active state based on the setting
  #         cron.write({'active': self.automatic_unlocking})

  @api.constrains('unlocking_duration')
  def _check_minimum_value(self):
    for record in self:
      if record.unlocking_duration < 5:
        raise ValidationError("Thời gian mở căn tự động phải lớn hơn hoặc bằng 5 phút.")

  # @api.model
  # def get_values(self):
  #     res = super(RealEstateSettingLocking, self).get_values()
  #     res.update(
  #         automatic_unlocking=True if self.env['ir.config_parameter'].sudo().get_param(
  #             'vitech_bds_project.automatic_unlocking',
  #             default='True') == 'True' else False,
  #         unlocking_duration=int
  #         (self.env['ir.config_parameter'].sudo().get_param('vitech_bds_project.unlocking_duration', default=15)),
  #     )
  #     print("res", res)
  #     return res
