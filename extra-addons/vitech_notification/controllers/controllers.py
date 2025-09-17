# -*- coding: utf-8 -*-
# from odoo import http


# class VitechNotification(http.Controller):
#     @http.route('/vitech_notification/vitech_notification', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/vitech_notification/vitech_notification/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('vitech_notification.listing', {
#             'root': '/vitech_notification/vitech_notification',
#             'objects': http.request.env['vitech_notification.vitech_notification'].search([]),
#         })

#     @http.route('/vitech_notification/vitech_notification/objects/<model("vitech_notification.vitech_notification"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('vitech_notification.object', {
#             'object': obj
#         })

