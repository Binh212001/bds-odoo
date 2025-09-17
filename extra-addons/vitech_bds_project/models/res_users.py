from odoo import fields, models, api


class ResUsers(models.Model):
    _inherit = 'res.users'

    favorite_project_ids = fields.Many2many('vitech.real.estate.project', 'project_favorite_user_rel', 'user_id',
                                            'project_id')

    # @api.model_create_multi
    # def create(self, vals_list):
    #     res = super(ResUsers, self).create(vals_list)
    #     for record in res:
    #         notification = self.env['vitech.real.estate.notification'].contructor_notification(name='User',
    #                                                                                            body='Đã tạo user: ' + res.name,
    #                                                                                            model_id='res.users',
    #                                                                                            view_type='form',
    #                                                                                            view_ref='base.view_users_form',
    #                                                                                            date_time=record.create_date,
    #                                                                                            display_name='Thông báo người dùng',
    #                                                                                            icon_src='/vitech_notification/static/img/employee.svg',
    #                                                                                            is_muted=False,
    #                                                                                            is_read=False,
    #                                                                                            is_hide=False,
    #                                                                                            user_id=self.env.user.id,
    #                                                                                            type_display='user',
    #                                                                                            record_id=record.id)
    #         self.env['vitech.real.estate.notification'].create(notification)
    #     return res
