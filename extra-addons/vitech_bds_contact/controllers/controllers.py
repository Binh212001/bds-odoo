# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request


class ContactController(http.Controller):

  @http.route('/vitech_bds_contact/show_share_contact_btn', type='json', auth='user')
  def show_share_contact_btn(self):
    is_mkt = request.env.user.has_group('vitech_real_estate_core.real_estate_group_marketing')
    is_sale = request.env.user.has_group('vitech_real_estate_core.real_estate_group_sale')
    is_admin = request.env.user.has_group('vitech_real_estate_core.real_estate_group_admin')
    # auto_share = True if request.env['ir.config_parameter'].sudo().get_param(
    #   'vitech_bds_contact.auto_share_contact',
    #   default='True') == 'True' else False
    # is_show = ((is_mkt and not is_sale) or is_admin) and not auto_share
    is_show = ((is_mkt and not is_sale) or is_admin)
    return {'is_show': is_show}

  @http.route('/vitech_bds_contact/get_top_contact', type='json', auth='user')
  def get_top_contact_api(self):
    res = request.env['partner.dashboard'].sudo().search([]).get_top_contact()
    print(res)
    return {'data': res}
