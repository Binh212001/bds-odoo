from odoo import fields, models, api
from odoo.exceptions import UserError
from datetime import datetime, timedelta


class RealEstateNotification(models.Model):
    _name = 'vitech.real.estate.notification'
    _description = 'vitech_real_estate_notification'
    _order = 'date_time desc'

    name = fields.Char(string="Name", )
    body = fields.Text(string="Body")
    model_id = fields.Char(string="Model id")
    view_type = fields.Selection([('list', 'List'),
                                  ('form', 'Form'),
                                  ('kanban', 'Kanban')],
                                 required=True, default='list')
    view_ref = fields.Char(string='view ref')
    date_time = fields.Datetime(string='Date time create', default=lambda self: fields.Datetime.now())
    display_name = fields.Char(string="Display Name")
    icon_src = fields.Char(string='Icon resouce')
    is_muted = fields.Integer(string="Mute")
    is_read = fields.Boolean(string="read")
    is_hide = fields.Boolean(string="hide")
    user_id = fields.Many2one(comodel_name='res.users', string="User", required=True)
    type_display = fields.Selection([('project', 'Project'),
                                     ('contact', 'Contact'),
                                     ('unit', 'Unit'),
                                     ('user', 'User')],
                                    required=True, default='list')
    record_id = fields.Integer(string='record id')

    # id: 1,
    # body: "Ví dụ thông báo về khách hàng",
    # datetime: DateTime.now(),
    # displayName: "Thông báo khách hàng",
    # iconSrc: "/vitech_notification/static/img/contact.svg",
    # muted: 0,
    # read: 0,
    # hide: 0,
    # onClick: "(isMarkAsRead) => isMarkAsRead ? console.log('mark as read') : console.log('on click action')",
    # onSwipeRight: "hasTouch() ? { action: () => {console.log('mark as read')}, icon: 'fa-times-circle', bgColor: 'bg-warning' } : undefined",

    def contructor_notification(self, name='', body='', model_id='', view_type='list', view_ref='',
                                date_time=fields.Datetime.now(),
                                display_name='', icon_src='', is_muted=False, is_read=False, is_hide=False,
                                user_id=None,
                                type_display='', record_id=None):
        return {
            'name': name,
            'body': body,
            'model_id': model_id,
            'view_type': view_type,
            'view_ref': view_ref,
            'date_time': date_time,
            'display_name': display_name,
            'icon_src': icon_src,
            'is_muted': is_muted,
            'is_read': is_read,
            'is_hide': is_hide,
            'user_id': user_id,
            'type_display': type_display,
            'record_id': record_id,
        }

    def get_formview_action(self, record_ids, res_model, view_type, view_ref):
        print(self, record_ids, res_model, view_type, view_ref)
        """ Return an action to open the document ``self``. This method is meant
            to be overridden in addons that want to give specific view ids for
            example.

        An optional access_uid holds the user that will access the document
        that could be different from the current user. """
        check_model = self.env['ir.model'].sudo().search([('model', '=', res_model)])
        if not check_model:
            return False

        record = self.env[res_model].search([('id', '=', record_ids)])
        if record:
            view_id = self.env.ref(view_ref)
            return {
                'name': ('Related Employees'),
                'type': 'ir.actions.act_window',
                'res_model': res_model,
                'view_mode': view_type,
                'views': [(view_id.id, view_type)],
                'res_id': record_ids,
                'domain': [('id', '=', record_ids)],
            }
        else:
            raise UserError('Bản ghi không tồn tại do đã xóa hoặc không tồn tại!')

    @api.model
    def _auto_unlink_notifications(self):
        self = self.sudo()
        current_time = datetime.now() - timedelta(days=30)
        notifications = self.search([('create_date', '!=', False), ('create_date', '<', current_time)])
        print('Dọn thông báo:', notifications)
        notifications.unlink()

    @api.model
    def create(self, vals):
        res = super(RealEstateNotification, self).create(vals)
        live_data = {'id': 1, 'name': 'Live Data from Backend'}
        # Send the live data to the frontend using the bus service
        channel = "vitech_notification"
        message = {
            "data": live_data,
            "channel": channel
        }
        self.env["bus.bus"]._sendone(channel, "notification", message)
        return res

    def button_get_form_notification(self):
        self.is_read = True
        check_model = self.env['ir.model'].sudo().search([('model', '=', self.model_id)])
        if not check_model:
            return False

        record = self.env[self.model_id].search([('id', '=', self.record_id)])
        if record:
            view_id = self.env.ref(self.view_ref)
            return {
                'name': ('Related Employees'),
                'type': 'ir.actions.act_window',
                'res_model': self.model_id,
                'view_mode': self.view_type,
                'views': [(view_id.id, self.view_type)],
                'res_id': self.record_id,
                'domain': [('id', '=', self.record_id)],
            }
        else:
            raise UserError('Bản ghi không tồn tại do đã xóa hoặc không tồn tại!')
