# -*- coding: utf-8 -*-
# from odoo import http


# class VitechBdsContact(http.Controller):
#     @http.route('/vitech_bds_contact/vitech_bds_contact', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/vitech_bds_contact/vitech_bds_contact/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('vitech_bds_contact.listing', {
#             'root': '/vitech_bds_contact/vitech_bds_contact',
#             'objects': http.request.env['vitech_bds_contact.vitech_bds_contact'].search([]),
#         })

#     @http.route('/vitech_bds_contact/vitech_bds_contact/objects/<model("vitech_bds_contact.vitech_bds_contact"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('vitech_bds_contact.object', {
#             'object': obj
#         })
