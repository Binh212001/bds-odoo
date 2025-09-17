# -*- coding: utf-8 -*-
# from odoo import http


# class AutomationShareContacts(http.Controller):
#     @http.route('/automation_share_contacts/automation_share_contacts', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/automation_share_contacts/automation_share_contacts/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('automation_share_contacts.listing', {
#             'root': '/automation_share_contacts/automation_share_contacts',
#             'objects': http.request.env['automation_share_contacts.automation_share_contacts'].search([]),
#         })

#     @http.route('/automation_share_contacts/automation_share_contacts/objects/<model("automation_share_contacts.automation_share_contacts"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('automation_share_contacts.object', {
#             'object': obj
#         })
