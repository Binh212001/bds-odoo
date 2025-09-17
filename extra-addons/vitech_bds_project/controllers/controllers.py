from odoo import http
from odoo.http import request
import json


class VitechBdsProject(http.Controller):
  @http.route('/show_estate/<int:userId>', type='json', auth='public')
  def dasboard(self, userId):
    flat_unit_of_employee = request.env['vitech.real.estate.locking'].search_read(
      [("create_uid", "=", userId)],
      ['display_name', 'code', 'unit_name', 'unit_code', 'attachment_ids', 'price'])

    for flat in flat_unit_of_employee:
      res = request.env['ir.attachment'].search_read([("id", "in", flat['attachment_ids'])])
      flat['images'] = res

    flat_purchased_of_employee = request.env['vitech.real.estate.invoice'].search_read(
      [("create_uid", "=", userId), ('state', '=', 'approved')],
      [])

    for flat in flat_purchased_of_employee:
      res = request.env['ir.attachment'].search_read([("id", "in", flat['attachment_ids'])])
      flat['images'] = res

    return {
      "estateList": flat_unit_of_employee,
      "purchased": flat_purchased_of_employee
    }

  # @http.route('/vitech_bds_project/vitech_bds_project', auth='public')
  # def index(self, **kw):
  #     return "Hello, world"
  #
  # @http.route('/vitech_bds_project/vitech_bds_project/objects', auth='public')
  # def list(self, **kw):
  #     return http.request.render('vitech_bds_project.listing', {
  #         'root': '/vitech_bds_project/vitech_bds_project',
  #         'objects': http.request.env['vitech_bds_project.vitech_bds_project'].search([]),
  #     })
  #
  # @http.route('/vitech_bds_project/vitech_bds_project/objects/<model("vitech_bds_project.vitech_bds_project"):obj>', auth='public')
  # def object(self, obj, **kw):
  #     return http.request.render('vitech_bds_project.object', {
  #         'object': obj
  #     })
