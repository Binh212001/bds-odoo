# -*- coding: utf-8 -*-
# from odoo import http


# class VitechRealEstateEmployee(http.Controller):
#     @http.route('/vitech_real_estate_employee/vitech_real_estate_employee', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/vitech_real_estate_employee/vitech_real_estate_employee/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('vitech_real_estate_employee.listing', {
#             'root': '/vitech_real_estate_employee/vitech_real_estate_employee',
#             'objects': http.request.env['vitech_real_estate_employee.vitech_real_estate_employee'].search([]),
#         })

#     @http.route('/vitech_real_estate_employee/vitech_real_estate_employee/objects/<model("vitech_real_estate_employee.vitech_real_estate_employee"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('vitech_real_estate_employee.object', {
#             'object': obj
#         })
