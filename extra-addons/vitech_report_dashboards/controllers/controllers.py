    # -*- coding: utf-8 -*-
from odoo import http, fields
from odoo.addons.sale_stock.models.res_company import company
from odoo.exceptions import AccessDenied
from odoo.http import request
from datetime import datetime


class ContactController(http.Controller):

  @http.route('/vitech_bds_contact/get_total_unit_lock', type='json', auth='user')
  def get_count_unit_lock_api(self, company):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      # raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
      request._cr.execute(f"""
                            select count(lk.id) from vitech_real_estate_locking as lk
                            left join vitech_real_estate_unit as unit on lk.unit_id = unit.id
                            left join vitech_real_estate_project as project on project.id = unit.project_id
                            where lk.state = 'approved' and project.company_id in %s
                            group by project.company_id
                        """, [tuple([company['id']])])
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        print("team", team.id)
        request._cr.execute(f"""
                                    select count(lk.id) from vitech_real_estate_locking as lk
                                    left join vitech_real_estate_unit as unit on lk.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    left join res_users as us on us.id = lk.create_uid
                                    left join vitech_real_estate_team as team on team.id = us.team_id
                                    where lk.state = 'approved' and team.id = %s  and project.company_id in %s
                                    group by us.id
                                        """, (team.id, tuple([company['id']])))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select count(lk.id) from vitech_real_estate_locking as lk
                                    left join vitech_real_estate_unit as unit on lk.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where lk.state = 'approved' and project.company_id in %s and lk.create_uid = %s
                                    group by project.company_id
                                    """, (tuple([company['id']]), user.id))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result}

  @http.route('/vitech_bds_contact/get_total_unit_lock_search', type='json', auth='user')
  def get_count_unit_lock_api_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      # raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
      request._cr.execute(f"""
                                select count(lk.id) from vitech_real_estate_locking as lk
                                left join vitech_real_estate_unit as unit on lk.unit_id = unit.id
                                left join vitech_real_estate_project as project on project.id = unit.project_id
                                where lk.state = 'approved' and project.company_id in %s
                                and lk.create_date between %s and %s
                                group by project.company_id
                            """, (tuple([company['id']]), fromDate, toDate))
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        print("team", team.id)
        request._cr.execute(f"""
                                        select count(lk.id) from vitech_real_estate_locking as lk
                                        left join vitech_real_estate_unit as unit on lk.unit_id = unit.id
                                        left join vitech_real_estate_project as project on project.id = unit.project_id
                                        left join res_users as us on us.id = lk.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        where lk.state = 'approved' and team.id = %s  and project.company_id in %s
                                        and lk.create_date between %s and %s
                                        group by us.id
                                            """, (team.id, tuple([company['id']]), fromDate, toDate))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select count(lk.id) from vitech_real_estate_locking as lk
                                    left join vitech_real_estate_unit as unit on lk.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where lk.state = 'approved' and project.company_id in %s and lk.create_uid = %s
                                    and lk.create_date between %s and %s
                                    group by project.company_id
                                    """, (tuple([company['id']]), user.id, fromDate, toDate))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result}

  @http.route('/vitech_bds_contact/get_total_unit_deposit', type='json', auth='user')
  def get_count_unit_deposit_api(self, company):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                            select count(depo.id) from vitech_real_estate_deposit as depo
                            left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                            left join vitech_real_estate_project as project on project.id = unit.project_id
                            where depo.state = 'approved' and project.company_id in %s
                            group by project.company_id
                        """, [tuple([company['id']])])
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        print("team", team.id)
        request._cr.execute(f"""
                                    select count(depo.id) from vitech_real_estate_deposit as depo
                                    left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    left join res_users as us on us.id = depo.create_uid
                                    left join vitech_real_estate_team as team on team.id = us.team_id
                                    where depo.state = 'approved' and project.company_id in %s and team.id = %s
                                    group by team.id
                                        """, (tuple([company['id']]), team.id))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select count(depo.id) from vitech_real_estate_deposit as depo
                                    left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where depo.state = 'approved' and project.company_id in %s and depo.create_uid = %s
                                    group by depo.create_uid
                                    """, (tuple([company['id']]), user.id))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    return {'data': result}

  @http.route('/vitech_bds_contact/get_total_unit_deposit_search', type='json', auth='user')
  def get_count_unit_deposit_api_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                select count(depo.id) from vitech_real_estate_deposit as depo
                                left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                left join vitech_real_estate_project as project on project.id = unit.project_id
                                where depo.state = 'approved' and project.company_id in %s
                                and depo.create_date between %s and %s
                                group by project.company_id
                            """, (tuple([company['id']]), fromDate, toDate))
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        print("team", team.id)
        request._cr.execute(f"""
                                        select count(depo.id) from vitech_real_estate_deposit as depo
                                        left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                        left join vitech_real_estate_project as project on project.id = unit.project_id
                                        left join res_users as us on us.id = depo.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        where depo.state = 'approved' and project.company_id in %s and team.id = %s
                                        and depo.create_date between %s and %s
                                        group by team.id
                                            """, (tuple([company['id']]), team.id, fromDate, toDate))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                select count(depo.id) from vitech_real_estate_deposit as depo
                                left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                left join vitech_real_estate_project as project on project.id = unit.project_id
                                where depo.state = 'approved' and project.company_id in %s and depo.create_uid = %s
                                and depo.create_date between %s and %s
                                group by depo.create_uid
                                """, (tuple([company['id']]), user.id, fromDate, toDate))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    return {'data': result}

  @http.route('/vitech_bds_contact/get_total_price_unit_deposit', type='json', auth='user')
  def get_sum_price_unit_deposit_api(self, company):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                select sum(unit.price) from vitech_real_estate_deposit as depo
                                left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                left join vitech_real_estate_project as project on project.id = unit.project_id
                                where depo.state = 'approved' and project.company_id in %s
                                group by project.company_id
                            """, [tuple([company['id']])])
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                    select sum(unit.price) from vitech_real_estate_deposit as depo
                                    left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    left join res_users as us on us.id = depo.create_uid
                                    left join vitech_real_estate_team as team on team.id = us.team_id
                                    where depo.state = 'approved' and project.company_id in %s and team.id = %s
                                    group by team.id
                                        """, (tuple([company['id']]), team.id))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select sum(unit.price) from vitech_real_estate_deposit as depo
                                    left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where depo.state = 'approved' and project.company_id in %s and depo.create_uid = %s
                                    group by depo.create_uid
                                    """, (tuple([company['id']]), user.id))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_total_price_unit_deposit_search', type='json', auth='user')
  def get_sum_price_unit_deposit_api_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                    select sum(unit.price) from vitech_real_estate_deposit as depo
                                    left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where depo.state = 'approved' and project.company_id in %s
                                    and depo.create_date between %s and %s
                                    group by project.company_id
                                """, (tuple([company['id']]), fromDate, toDate))
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                        select sum(unit.price) from vitech_real_estate_deposit as depo
                                        left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                        left join vitech_real_estate_project as project on project.id = unit.project_id
                                        left join res_users as us on us.id = depo.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        where depo.state = 'approved' and project.company_id in %s and team.id = %s
                                        group by team.id
                                            """, (tuple([company['id']]), team.id))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select sum(unit.price) from vitech_real_estate_deposit as depo
                                    left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    left join res_users as us on us.id = depo.create_uid
                                    left join vitech_real_estate_team as team on team.id = us.team_id
                                    where depo.state = 'approved' and project.company_id in %s and team.id = %s
                                    and depo.create_date between %s and %s
                                    group by team.id
                                        """, (tuple([company['id']]), user.id, fromDate, toDate))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_total_price_unit_deposit_pending', type='json', auth='user')
  def get_sum_price_unit_deposit_pending_api(self, company):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                    select sum(unit.price) from vitech_real_estate_deposit as depo
                                    left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where depo.state = 'pending' and project.company_id in %s
                                    group by project.company_id
                                """, [tuple([company['id']])])
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                        select sum(unit.price) from vitech_real_estate_deposit as depo
                                        left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                        left join vitech_real_estate_project as project on project.id = unit.project_id
                                        left join res_users as us on us.id = depo.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        where depo.state = 'pending' and project.company_id in %s and team.id = %s
                                        group by team.id
                                            """, (tuple([company['id']]), team.id))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                        select sum(unit.price) from vitech_real_estate_deposit as depo
                                        left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                        left join vitech_real_estate_project as project on project.id = unit.project_id
                                        where depo.state = 'pending' and project.company_id in %s and depo.create_uid = %s
                                        group by depo.create_uid
                                        """, (tuple([company['id']]), user.id))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_total_price_unit_deposit_pending_search', type='json', auth='user')
  def get_sum_price_unit_deposit_pending_api_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                    select sum(unit.price) from vitech_real_estate_deposit as depo
                                    left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where depo.state = 'pending' and project.company_id in %s
                                    and depo.create_date between %s and %s
                                    group by project.company_id
                                    """, (tuple([company['id']]), fromDate, toDate))
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                        select sum(unit.price) from vitech_real_estate_deposit as depo
                                        left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                        left join vitech_real_estate_project as project on project.id = unit.project_id
                                        left join res_users as us on us.id = depo.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        where depo.state = 'pending' and project.company_id in  %s and team.id = %s
                                        and depo.create_date between %s and %s
                                        group by team.id
                                        """, (tuple([company['id']]), team.id, fromDate, toDate))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select sum(unit.price) from vitech_real_estate_deposit as depo
                                    left join vitech_real_estate_unit as unit on depo.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where depo.state = 'pending' and project.company_id in  %s and depo.create_uid =  %s
                                    and depo.create_date between %s and %s
                                    group by depo.create_uid
                                    """, (tuple([company['id']]), user.id, fromDate, toDate))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_total_unit_invoice', type='json', auth='user')
  def get_count_unit_invoice_api(self, company):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                select count(inv.id) from vitech_real_estate_invoice as inv 
                                left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                left join vitech_real_estate_project as project on project.id = unit.project_id
                                where inv.state = 'approved' and project.company_id in %s
                                group by project.company_id
                            """, [tuple([company['id']])])
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                    select count(inv.id) from vitech_real_estate_invoice as inv 
                                    left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    left join res_users as us on us.id = inv.create_uid
                                    left join vitech_real_estate_team as team on team.id = us.team_id
                                    where inv.state = 'approved' and project.company_id in %s and team.id = %s
                                    group by team.id
                                        """, (tuple([company['id']]), team.id))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select count(inv.id) from vitech_real_estate_invoice as inv 
                                    left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where inv.state = 'approved' and project.company_id in %s and inv.create_uid = %s
                                    group by inv.create_uid
                                    """, (tuple([company['id']]), user.id))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result}

  @http.route('/vitech_bds_contact/get_total_unit_invoice_search', type='json', auth='user')
  def get_count_unit_invoice_api_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                select count(inv.id) from vitech_real_estate_invoice as inv 
                                left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                left join vitech_real_estate_project as project on project.id = unit.project_id
                                where inv.state = 'approved' and project.company_id in %s
                                and inv.create_date between %s and %s
                                group by project.company_id
                                """, (tuple([company['id']]), fromDate, toDate))
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                        select count(inv.id) from vitech_real_estate_invoice as inv 
                                        left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                        left join vitech_real_estate_project as project on project.id = unit.project_id
                                        left join res_users as us on us.id = inv.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        where inv.state = 'approved' and project.company_id in %s and team.id = %s
                                        and inv.create_date between %s and %s
                                        group by team.id
                                            """, (tuple([company['id']]), team.id, fromDate, toDate))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                        select count(inv.id) from vitech_real_estate_invoice as inv 
                                        left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                        left join vitech_real_estate_project as project on project.id = unit.project_id
                                        where inv.state = 'approved' and project.company_id in %s and inv.create_uid = %s
                                        and inv.create_date between %s and %s
                                        group by inv.create_uid
                                        """, (tuple([company['id']]), user.id))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result}

  @http.route('/vitech_bds_contact/get_total_price_unit_invoice', type='json', auth='user')
  def get_sum_price_unit_api(self, company):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                select sum(inv.price) from vitech_real_estate_invoice as inv 
                                left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                left join vitech_real_estate_project as project on project.id = unit.project_id
                                where inv.state = 'approved' and project.company_id in %s
                                group by project.company_id
                                """, [tuple([company['id']])])
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                    select sum(inv.price) from vitech_real_estate_invoice as inv 
                                    left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    left join res_users as us on us.id = inv.create_uid
                                    left join vitech_real_estate_team as team on team.id = us.team_id
                                    where inv.state = 'approved' and project.company_id in %s and team.id = %s
                                    group by team.id
                                        """, (tuple([company['id']]), team.id))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select sum(inv.price) from vitech_real_estate_invoice as inv 
                                    left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where inv.state = 'approved' and project.company_id in %s and inv.create_uid = %s
                                    group by inv.create_uid
                                    """, (tuple([company['id']]), user.id))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_total_price_unit_invoice_search', type='json', auth='user')
  def get_sum_price_unit_api_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                    select sum(inv.price) from vitech_real_estate_invoice as inv 
                                    left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where inv.state = 'approved' and project.company_id in %s
                                    and inv.create_date between %s and %s
                                    group by project.company_id
                                    """, (tuple([company['id']]), fromDate, toDate))
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                        select sum(inv.price) from vitech_real_estate_invoice as inv 
                                        left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                        left join vitech_real_estate_project as project on project.id = unit.project_id
                                        left join res_users as us on us.id = inv.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        where inv.state = 'approved' and project.company_id in %s and team.id = %s
                                        and inv.create_date between %s and %s
                                        group by team.id
                                            """, (tuple([company['id']]), team.id, fromDate, toDate))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select sum(inv.price) from vitech_real_estate_invoice as inv 
                                    left join vitech_real_estate_unit as unit on inv.unit_id = unit.id
                                    left join vitech_real_estate_project as project on project.id = unit.project_id
                                    where inv.state = 'approved' and project.company_id in %s and inv.create_uid = %s
                                    and inv.create_date between %s and %s
                                    group by inv.create_uid
                                    """, (tuple([company['id']]), user.id, fromDate, toDate))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_record_unit_project', type='json', auth='user')
  def get_record_unit_project(self, company):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                    select project.id, project.name, count(unit.id) as number_of_units from vitech_real_estate_unit as unit
                                    left join vitech_real_estate_project as project on unit.project_id = project.id
                                    where unit.state = 'purchased' and project.company_id in %s
                                    group by project.id
                                    order by project.id
                                    """, [tuple([company['id']])])
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                    select project.id, project.name, count(unit.id) as number_of_units 
                                    from vitech_real_estate_unit as unit
                                    left join vitech_real_estate_project as project on unit.project_id = project.id
                                    left join vitech_real_estate_invoice as inv on inv.unit_id = unit.id
                                    left join res_users as us on us.id = inv.create_uid
                                    left join vitech_real_estate_team as team on team.id = us.team_id
                                    where unit.state = 'purchased' and project.company_id in %s and team.id = %s
                                    group by project.id
                                    order by project.id
                                    """, (tuple([company['id']]), team.id))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select project.id, project.name, count(unit.id) as number_of_units 
                                    from vitech_real_estate_unit as unit
                                    left join vitech_real_estate_project as project on unit.project_id = project.id
                                    left join vitech_real_estate_invoice as inv on inv.unit_id = unit.id
                                    where unit.state = 'purchased' and project.company_id in %s and inv.create_uid = %s
                                    group by project.id
                                    order by project.id
                                    """, (tuple([company['id']]), user.id))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result}

  @http.route('/vitech_bds_contact/get_record_unit_project_filter', type='json', auth='user')
  def get_record_unit_project_filter(self, company, year):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                        select project.id, project.name, count(unit.id) as number_of_units from vitech_real_estate_unit as unit
                                        left join vitech_real_estate_project as project on unit.project_id = project.id
                                        where unit.state = 'purchased' and project.company_id in %s
                                        and EXTRACT(YEAR FROM project.create_date) = %s
                                        group by project.id
                                        order by project.id
                                        """, (tuple([company['id']]), year))
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                    select project.id, project.name, count(unit.id) as number_of_units 
                                    from vitech_real_estate_unit as unit
                                    left join vitech_real_estate_project as project on unit.project_id = project.id
                                    left join vitech_real_estate_invoice as inv on inv.unit_id = unit.id
                                    left join res_users as us on us.id = inv.create_uid
                                    left join vitech_real_estate_team as team on team.id = us.team_id
                                    where unit.state = 'purchased' and project.company_id in %s and team.id = %s
                                    and EXTRACT(YEAR FROM project.create_date) = %s
                                    group by project.id
                                    order by project.id
                                        """, (tuple([company['id']]), team.id, year))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select project.id, project.name, count(unit.id) as number_of_units 
                                    from vitech_real_estate_unit as unit
                                    left join vitech_real_estate_project as project on unit.project_id = project.id
                                    left join vitech_real_estate_invoice as inv on inv.unit_id = unit.id
                                    where unit.state = 'purchased' and project.company_id in %s and inv.create_uid = %s
                                    and EXTRACT(YEAR FROM project.create_date) = %s
                                    group by project.id
                                    order by project.id
                                    """, (tuple([company['id']]), user.id, year))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_price_in_year', type='json', auth='user')
  def get_price_in_year(self, company):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                WITH months AS (
                                    SELECT generate_series(1, 12) AS month
                                )
                                SELECT 
                                    months.month, 
                                    COALESCE(SUM(filtered_inv.price), 0) as total 
                                FROM 
                                    months 
                                LEFT JOIN (
                                    SELECT 
                                        inv.price, 
                                        EXTRACT(MONTH FROM inv.create_date) AS month
                                    FROM 
                                        vitech_real_estate_invoice AS inv
                                    LEFT JOIN 
                                        vitech_real_estate_project AS project 
                                    ON 
                                        project.id = inv.project_id 
                                    WHERE 
                                        EXTRACT(YEAR FROM inv.create_date) = %s
                                        AND inv.state = 'approved'
                                        AND project.company_id IN %s
                                ) AS filtered_inv 
                                ON 
                                    months.month = filtered_inv.month
                                GROUP BY 
                                    months.month
                                ORDER BY 
                                    months.month;
    
                                """, (fields.Datetime.now().year, tuple([company['id']])))
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                    WITH months AS (
                                        SELECT generate_series(1, 12) AS month
                                    )
                                    SELECT 
                                        months.month, 
                                        COALESCE(SUM(filtered_inv.price), 0) as total 
                                    FROM 
                                        months 
                                    LEFT JOIN (
                                        SELECT 
                                            inv.price, 
                                            EXTRACT(MONTH FROM inv.create_date) AS month
                                        FROM 
                                            vitech_real_estate_invoice AS inv
                                        LEFT JOIN 
                                            vitech_real_estate_project AS project 
                                        ON 
                                            project.id = inv.project_id 
                                        left join res_users as us on us.id = inv.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        WHERE 
                                            EXTRACT(YEAR FROM inv.create_date) = %s
                                            AND inv.state = 'approved'
                                            AND project.company_id IN %s
                                            and team.id = %s
                                    ) AS filtered_inv 
                                    ON 
                                        months.month = filtered_inv.month
                                    GROUP BY 
                                        months.month
                                    ORDER BY 
                                        months.month;
                                        """, (fields.Datetime.now().year, tuple([company['id']]), team.id))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    WITH months AS (
                                        SELECT generate_series(1, 12) AS month
                                    )
                                    SELECT 
                                        months.month, 
                                        COALESCE(SUM(filtered_inv.price), 0) as total 
                                    FROM 
                                        months 
                                    LEFT JOIN (
                                        SELECT 
                                            inv.price, 
                                            EXTRACT(MONTH FROM inv.create_date) AS month
                                        FROM 
                                            vitech_real_estate_invoice AS inv
                                        LEFT JOIN 
                                            vitech_real_estate_project AS project 
                                        ON 
                                            project.id = inv.project_id 
                                        WHERE 
                                            EXTRACT(YEAR FROM inv.create_date) = %s
                                            AND inv.state = 'approved'
                                            AND project.company_id IN %s
                                            and inv.create_uid = %s
                                    ) AS filtered_inv 
                                    ON 
                                        months.month = filtered_inv.month
                                    GROUP BY 
                                        months.month
                                    ORDER BY 
                                        months.month;
                                    """, (fields.Datetime.now().year, tuple([company['id']]), user.id))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.name}

  @http.route('/vitech_bds_contact/get_price_in_year_filter', type='json', auth='user')
  def get_price_in_year_filter(self, company, year):
    user = request.env.user
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                WITH months AS (
                                    SELECT generate_series(1, 12) AS month
                                )
                                SELECT 
                                    months.month, 
                                    COALESCE(SUM(filtered_inv.price), 0) as total 
                                FROM 
                                    months 
                                LEFT JOIN (
                                    SELECT 
                                        inv.price, 
                                        EXTRACT(MONTH FROM inv.create_date) AS month
                                    FROM 
                                        vitech_real_estate_invoice AS inv
                                    LEFT JOIN 
                                        vitech_real_estate_project AS project 
                                    ON 
                                        project.id = inv.project_id 
                                    WHERE 
                                        EXTRACT(YEAR FROM inv.create_date) = %s
                                        AND inv.state = 'approved'
                                        AND project.company_id IN %s
                                ) AS filtered_inv 
                                ON 
                                    months.month = filtered_inv.month
                                GROUP BY 
                                    months.month
                                ORDER BY 
                                    months.month;

                                """, (year, tuple([company['id']])))
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                    WITH months AS (
                                        SELECT generate_series(1, 12) AS month
                                    )
                                    SELECT 
                                        months.month, 
                                        COALESCE(SUM(filtered_inv.price), 0) as total 
                                    FROM 
                                        months 
                                    LEFT JOIN (
                                        SELECT 
                                            inv.price, 
                                            EXTRACT(MONTH FROM inv.create_date) AS month
                                        FROM 
                                            vitech_real_estate_invoice AS inv
                                        LEFT JOIN 
                                            vitech_real_estate_project AS project 
                                        ON 
                                            project.id = inv.project_id 
                                        left join res_users as us on us.id = inv.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        WHERE 
                                            EXTRACT(YEAR FROM inv.create_date) = %s
                                            AND inv.state = 'approved'
                                            AND project.company_id IN %s
                                            and team.id = %s
                                    ) AS filtered_inv 
                                    ON 
                                        months.month = filtered_inv.month
                                    GROUP BY 
                                        months.month
                                    ORDER BY 
                                        months.month;
                                        """, (year, tuple([company['id']]), team.id))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    WITH months AS (
                                        SELECT generate_series(1, 12) AS month
                                    )
                                    SELECT 
                                        months.month, 
                                        COALESCE(SUM(filtered_inv.price), 0) as total 
                                    FROM 
                                        months 
                                    LEFT JOIN (
                                        SELECT 
                                            inv.price, 
                                            EXTRACT(MONTH FROM inv.create_date) AS month
                                        FROM 
                                            vitech_real_estate_invoice AS inv
                                        LEFT JOIN 
                                            vitech_real_estate_project AS project 
                                        ON 
                                            project.id = inv.project_id 
                                        WHERE 
                                            EXTRACT(YEAR FROM inv.create_date) = %s
                                            AND inv.state = 'approved'
                                            AND project.company_id IN %s
                                            and inv.create_uid = %s
                                    ) AS filtered_inv 
                                    ON 
                                        months.month = filtered_inv.month
                                    GROUP BY 
                                        months.month
                                    ORDER BY 
                                        months.month;
                                    """, (year, tuple([company['id']]), user.id))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_top_project_sale', type='json', auth='user')
  def get_top_project_sale(self, company):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                    select pro.name, count(unit.id) as units, sum(inv.price) as price from vitech_real_estate_invoice as inv
                                    left join vitech_real_estate_unit as unit on unit.id = inv.unit_id
                                    left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                    where inv.state = 'approved' and pro.company_id in %s
                                    group by pro.name
                                    order by count(unit.id) desc,sum(inv.price) desc
                                    """, [tuple([company['id']])])
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                    select pro.name, count(unit.id) as units, sum(inv.price) as price from vitech_real_estate_invoice as inv
                                    left join vitech_real_estate_unit as unit on unit.id = inv.unit_id
                                    left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                    left join res_users as us on us.id = inv.create_uid
                                    left join vitech_real_estate_team as team on team.id = us.team_id
                                    where inv.state = 'approved' and pro.company_id in %s and team.id = %s
                                    group by pro.name
                                    order by count(unit.id) desc,sum(inv.price) desc
                                        """, (tuple([company['id']]), team.id))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                select pro.name, count(unit.id) as units, sum(inv.price) as price from vitech_real_estate_invoice as inv
                                left join vitech_real_estate_unit as unit on unit.id = inv.unit_id
                                left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                where inv.state = 'approved' and pro.company_id in %s and inv.create_uid = %s
                                group by pro.name
                                order by count(unit.id) desc,sum(inv.price) desc
                                    """, (tuple([company['id']]), user.id))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_top_project_sale_search', type='json', auth='user')
  def get_top_project_sale_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
      request._cr.execute(f"""
                                    select pro.name, count(unit.id) as units, sum(inv.price) as price from vitech_real_estate_invoice as inv
                                    left join vitech_real_estate_unit as unit on unit.id = inv.unit_id
                                    left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                    where inv.state = 'approved' and pro.company_id in %s
                                    and inv.create_date between %s and %s
                                    group by pro.name
                                    order by count(unit.id) desc,sum(inv.price) desc
                                        """, (tuple([company['id']]), fromDate, toDate))
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale_director') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      if (team.id):
        request._cr.execute(f"""
                                    select pro.name, count(unit.id) as units, sum(inv.price) as price from vitech_real_estate_invoice as inv
                                    left join vitech_real_estate_unit as unit on unit.id = inv.unit_id
                                    left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                    left join res_users as us on us.id = inv.create_uid
                                    left join vitech_real_estate_team as team on team.id = us.team_id
                                    where inv.state = 'approved' and pro.company_id in %s and team.id = %s
                                    and inv.create_date between %s and %s
                                    group by pro.name
                                    order by count(unit.id) desc,sum(inv.price) desc
                                    """, (tuple([company['id']]), team.id, fromDate, toDate))
      else:
        raise AccessDenied("Bạn không thuộc team nào.")
    elif user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
            'vitech_real_estate_core.real_estate_group_admin'):
      request._cr.execute(f"""
                                    select pro.name, count(unit.id) as units, sum(inv.price) as price from vitech_real_estate_invoice as inv
                                    left join vitech_real_estate_unit as unit on unit.id = inv.unit_id
                                    left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                    where inv.state = 'approved' and pro.company_id in %s and inv.create_uid = %s
                                    and inv.create_date between %s and %s
                                    group by pro.name
                                    order by count(unit.id) desc,sum(inv.price) desc
                                        """, (tuple([company['id']]), user.id, fromDate, toDate))
    else:
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_count_unit_sale', type='json', auth='user')
  def get_count_unit_sale(self, company):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    # if not team:
    #     raise AccessDenied("Bạn không thuộc team nào để xem báo cáo.")
    if (not user.has_group('vitech_real_estate_core.real_estate_group_sale_director')
            or (user.has_group('vitech_real_estate_core.real_estate_group_admin') and not user.has_group(
              'vitech_real_estate_core.real_estate_branch_general'))):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    if not team:
      if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
        request._cr.execute(f"""
                                        select count(inv.id) from vitech_real_estate_invoice as inv
                                        left join res_users as us ON us.id = inv.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                        where inv.state = 'approved' and pro.company_id in %s
                                        and inv.create_uid is not NULL and us.team_id is not NULL
                                        group by inv.state 
                                        """, [tuple(company)])
      else:
        raise AccessDenied("Bạn không phải là leader của team nào!")
    else:
      request._cr.execute(f"""
                                select count(inv.id) from vitech_real_estate_invoice as inv
                                left join res_users as us ON us.id = inv.create_uid
                                left join vitech_real_estate_team as team on team.id = us.team_id
                                left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                where inv.state = 'approved' and us.team_id = %s
                                and inv.create_uid is not NULL and us.team_id is not NULL
                                group by us.team_id
                                    """, [team.id])
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result}

  @http.route('/vitech_bds_contact/get_count_unit_sale_search', type='json', auth='user')
  def get_count_unit_sale_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = user.company_id
    team = user.team_id
    # if not team:
    #     raise AccessDenied("Bạn không thuộc team nào để xem báo cáo.")
    if (not user.has_group('vitech_real_estate_core.real_estate_group_sale_director')
            or (user.has_group('vitech_real_estate_core.real_estate_group_admin') and not user.has_group(
              'vitech_real_estate_core.real_estate_branch_general'))):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    if not team:
      if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
        request._cr.execute(f"""
                                        select count(inv.id) from vitech_real_estate_invoice as inv
                                        left join res_users as us ON us.id = inv.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                        where inv.state = 'approved' and pro.company_id in %s
                                        and inv.create_date between %s and %s
                                        and inv.create_uid is not NULL and us.team_id is not NULL
                                        group by inv.state
                                        """, (tuple(company), fromDate, toDate))
      else:
        raise AccessDenied("Bạn không phải là leader của team nào!")
    else:
      request._cr.execute(f"""
                                    select count(inv.id) from vitech_real_estate_invoice as inv
                                    left join res_users as us ON us.id = inv.create_uid
                                    left join vitech_real_estate_team as team on team.id = us.team_id
                                    left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                    where inv.state = 'approved' and us.team_id = %s
                                    and inv.create_date between %s and %s
                                    and inv.create_uid is not NULL and us.team_id is not NULL
                                    group by us.team_id
                                        """, [team.id])
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result}

  @http.route('/vitech_bds_contact/get_sum_price_unit_sale', type='json', auth='user')
  def get_sum_price_unit_sale(self, company):
    user = request.env.user
    current_company = user.company_id
    current_company = request.env.company.name
    print(current_company)
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_sale_director') or (
            user.has_group('vitech_real_estate_core.real_estate_group_admin') and not user.has_group(
            'vitech_real_estate_core.real_estate_branch_general')):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    if not team:
      if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
        request._cr.execute(f"""
                                        select sum(inv.price) from vitech_real_estate_invoice as inv
                                        left join res_users as us ON us.id = inv.create_uid
                                        left join vitech_real_estate_team as team on team.id = us.team_id
                                        left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                        where inv.state = 'approved' and pro.company_id in %s
                                        and inv.create_uid is not NULL and us.team_id is not NULL
                                        group by inv.state
                                        """, [tuple(company)])
      else:
        raise AccessDenied("Bạn không phải là leader của team nào!")
    else:
      request._cr.execute(f"""
                                select sum(inv.price) from vitech_real_estate_invoice as inv
                                left join res_users as us ON us.id = inv.create_uid
                                left join vitech_real_estate_team as team on team.id = us.team_id
                                left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                where inv.state = 'approved' and us.team_id = %s
                                and inv.create_uid is not NULL and us.team_id is not NULL
                                group by us.team_id
                                """, [team.id])
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_sum_price_unit_sale_search', type='json', auth='user')
  def get_sum_price_unit_sale_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = user.company_id
    current_company = request.env.company.name
    print(current_company)
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_sale_director') or (
            user.has_group('vitech_real_estate_core.real_estate_group_admin') and not user.has_group(
      'vitech_real_estate_core.real_estate_branch_general')):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    if not team:
      if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
        request._cr.execute(f"""
                                           select sum(inv.price) from vitech_real_estate_invoice as inv
                                           left join res_users as us ON us.id = inv.create_uid
                                           left join vitech_real_estate_team as team on team.id = us.team_id
                                           left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                           where inv.state = 'approved' and pro.company_id in %s
                                           and inv.create_date between %s and %s
                                           and inv.create_uid is not NULL and us.team_id is not NULL
                                           group by inv.state
                                           """, (tuple(company), fromDate, toDate))
      else:
        raise AccessDenied("Bạn không phải là leader của team nào!")
    else:
      request._cr.execute(f"""
                                   select sum(inv.price) from vitech_real_estate_invoice as inv
                                   left join res_users as us ON us.id = inv.create_uid
                                   left join vitech_real_estate_team as team on team.id = us.team_id
                                   left join vitech_real_estate_project as pro on pro.id = inv.project_id
                                   where inv.state = 'approved' and us.team_id = %s
                                   and inv.create_date between %s and %s
                                   and inv.create_uid is not NULL and us.team_id is not NULL
                                   group by us.team_id
                                   """, (team.id, fromDate, toDate))
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_table_top_sale', type='json', auth='user')
  def get_table_top_sale(self, company):
    user = request.env.user
    current_company = request.env.company.name
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_sale_director') or (
            user.has_group('vitech_real_estate_core.real_estate_group_admin') and not user.has_group(
            'vitech_real_estate_core.real_estate_branch_general')):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    if not team:
      if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
        request._cr.execute(f"""
                                        select pn.complete_name, COALESCE(count(inv.id), 0), COALESCE(SUM(inv.price), 0) 
                                        from (select us.id,us.partner_id from vitech_real_estate_team as team 
                                            left join res_users as us on us.team_id = team.id
                                            where us.company_id in %s ) as us
                                        left join vitech_real_estate_invoice as inv on us.id = inv.create_uid and inv.state = 'approved' 
                                        left join vitech_real_estate_project as pro on pro.id = inv.project_id and pro.company_id in %s
                                        left join res_partner as pn on pn.id = us.partner_id
                                        group by us.id, pn.complete_name
                                        """, (tuple(company), tuple(company)))
      else:
        raise AccessDenied("Bạn không phải là leader của team nào!")
    else:
      request._cr.execute(f"""
                                select pn.complete_name, COALESCE(count(inv.id), 0), COALESCE(SUM(inv.price), 0) 
                                from (select us.id,us.partner_id from vitech_real_estate_team as team 
                                    left join res_users as us on us.team_id = team.id
                                    where team.id = %s ) as us
                                left join vitech_real_estate_invoice as inv on us.id = inv.create_uid and inv.state = 'approved' 
                                left join vitech_real_estate_project as pro on pro.id = inv.project_id and pro.company_id in %s
                                left join res_partner as pn on pn.id = us.partner_id
                                group by us.id, pn.complete_name
                                """, (team.id, tuple(company)))
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_table_top_sale_search', type='json', auth='user')
  def get_table_top_sale_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = request.env.company.name
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_sale_director') or (
            user.has_group('vitech_real_estate_core.real_estate_group_admin') and not user.has_group(
      'vitech_real_estate_core.real_estate_branch_general')):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    if not team:
      if user.has_group('vitech_real_estate_core.real_estate_branch_general'):
        request._cr.execute(f"""
                                    select pn.complete_name, COALESCE(count(inv.id), 0), COALESCE(SUM(inv.price), 0) 
                                    from (select us.id,us.partner_id from vitech_real_estate_team as team 
                                        left join res_users as us on us.team_id = team.id
                                        where us.company_id in %s) as us
                                    left join vitech_real_estate_invoice as inv on us.id = inv.create_uid and inv.state = 'approved' and inv.create_date between %s and %s
                                    left join vitech_real_estate_project as pro on pro.id = inv.project_id and pro.company_id in %s
                                    left join res_partner as pn on pn.id = us.partner_id
                                    group by us.id, pn.complete_name
                                    """, (tuple(company), fromDate, toDate, tuple(company)))
      else:
        raise AccessDenied("Bạn không phải là leader của team nào!")
    else:
      request._cr.execute(f"""
                                    select pn.complete_name, COALESCE(count(inv.id), 0), COALESCE(SUM(inv.price), 0) 
                                    from (select us.id,us.partner_id from vitech_real_estate_team as team 
                                        left join res_users as us on us.team_id = team.id
                                        where team.id = %s ) as us
                                    left join vitech_real_estate_invoice as inv on us.id = inv.create_uid and inv.state = 'approved' and inv.create_date between %s and %s
                                    left join vitech_real_estate_project as pro on pro.id = inv.project_id and pro.company_id in %s
                                    left join res_partner as pn on pn.id = us.partner_id
                                    group by us.id, pn.complete_name
                                    """, (team.id, fromDate, toDate, tuple(company)))
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_price_unit_branch', type='json', auth='user')
  def get_price_unit_branch(self, company):
    user = request.env.user
    current_company = request.env.company.name
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_general'):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    request._cr.execute(f"""
                                    select sum(inv.price) from vitech_real_estate_invoice as inv
                                    left join vitech_real_estate_unit as unit on unit.id = inv.unit_id
                                    left join vitech_real_estate_project as pro on pro.id = unit.project_id
                                    where inv.state = 'approved' and pro.company_id in %s
                                    group by inv.state
                                    """, [tuple(company)])
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_price_unit_branch_search', type='json', auth='user')
  def get_price_unit_branch_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = request.env.company.name
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_general'):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    request._cr.execute(f"""
                            select sum(inv.price) from vitech_real_estate_invoice as inv
                            left join vitech_real_estate_unit as unit on unit.id = inv.unit_id
                            left join vitech_real_estate_project as pro on pro.id = unit.project_id
                            where inv.state = 'approved' and pro.company_id in %s
                            and inv.create_date between %s and %s
                            group by inv.state
                            """, (tuple(company), fromDate, toDate))
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_count_unit_branch', type='json', auth='user')
  def get_count_unit_branch(self, company):
    user = request.env.user
    current_company = request.env.company.name
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_general'):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    request._cr.execute(f"""
                                select count(inv.id) from vitech_real_estate_invoice as inv
                                left join vitech_real_estate_unit as unit on unit.id = inv.unit_id
                                left join vitech_real_estate_project as pro on pro.id = unit.project_id
                                where inv.state = 'approved' and pro.company_id in %s
                                group by inv.state
                                """, [tuple(company)])
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result}

  @http.route('/vitech_bds_contact/get_count_unit_branch_search', type='json', auth='user')
  def get_count_unit_branch_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = request.env.company.name
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_general'):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    request._cr.execute(f"""
                            select count(inv.id) from vitech_real_estate_invoice as inv
                            left join vitech_real_estate_unit as unit on unit.id = inv.unit_id
                            left join vitech_real_estate_project as pro on pro.id = unit.project_id
                            where inv.state = 'approved' and pro.company_id in %s
                            and inv.create_date between %s and %s
                            group by inv.state
                            """, (tuple(company), fromDate, toDate))
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result}

  @http.route('/vitech_bds_contact/get_top_sale_project_branch', type='json', auth='user')
  def get_top_sale_project_branch(self, company):
    user = request.env.user
    current_company = request.env.company.name
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_general'):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    request._cr.execute(f"""
                                select cp.name,COALESCE(count(pro.id), 0) as count_project,COALESCE(sum(inv.price), 0) as sum_price,COALESCE(ceil(avg(inv.price)), 0) as avg_price, cp.name
                                from res_company as cp 
                                left join vitech_real_estate_project as pro on cp.id = pro.company_id 
                                left join vitech_real_estate_invoice as inv on pro.id = inv.project_id and inv.state = 'approved'
                                where cp.id in %s
                                group by cp.name,cp.id
                                    """, [tuple(company)])
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_top_sale_project_branch_search', type='json', auth='user')
  def get_top_sale_project_branch_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = request.env.company.name
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_general'):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    request._cr.execute(f"""
                                select cp.name,COALESCE(count(pro.id), 0) as count_project,COALESCE(sum(inv.price), 0) as sum_price,COALESCE(ceil(avg(inv.price)), 0) as avg_price, cp.name
                                from res_company as cp 
                                left join vitech_real_estate_project as pro on cp.id = pro.company_id 
                                left join vitech_real_estate_invoice as inv on pro.id = inv.project_id and inv.state = 'approved' and inv.create_date between %s and %s
                                where cp.id in %s
                                group by cp.name,cp.id
                                """, (fromDate, toDate, tuple(company)))
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_top_unit_project_branch', type='json', auth='user')
  def get_top_unit_project_branch(self, company):
    user = request.env.user
    current_company = request.env.company.name
    print(request.env.company)
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_general'):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    request._cr.execute(f"""
                                select pro.name,COALESCE(count(unit.id), 0) as count_unit,COALESCE(sum(inv.price), 0) as sum_price,COALESCE(ceil(avg(inv.price)), 0)  as avg_price, cp.name
                                from res_company as cp
                                right join vitech_real_estate_project as pro on cp.id = pro.company_id
                                left join vitech_real_estate_invoice as inv on pro.id = inv.project_id and inv.state = 'approved'
                                left join vitech_real_estate_unit as unit on unit.project_id = pro.id and unit.id = inv.unit_id
                                where cp.id in %s
                                group by pro.name,pro.id, cp.name
                                order by COALESCE(count(unit.id), 0) desc
                                        """, [tuple(company)])
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}

  @http.route('/vitech_bds_contact/get_top_unit_project_branch_search', type='json', auth='user')
  def get_top_unit_project_branch_search(self, company, fromDate, toDate):
    user = request.env.user
    current_company = request.env.company.name
    print(request.env.company)
    team = user.team_id
    if not user.has_group('vitech_real_estate_core.real_estate_group_general'):
      raise AccessDenied("Bạn không có quyền truy cập vào chức năng này.")
    request._cr.execute(f"""
                                select pro.name,COALESCE(count(unit.id), 0) as count_unit,COALESCE(sum(inv.price), 0) as sum_price,COALESCE(ceil(avg(inv.price)), 0)  as avg_price, cp.name
                                from res_company as cp
                                right join vitech_real_estate_project as pro on cp.id = pro.company_id
                                left join vitech_real_estate_invoice as inv on pro.id = inv.project_id and inv.state = 'approved' and inv.create_date between %s and %s
                                left join vitech_real_estate_unit as unit on unit.project_id = pro.id and unit.id = inv.unit_id
                                where cp.id in %s
                                group by pro.name,pro.id, cp.name
                                order by COALESCE(count(unit.id), 0) desc
                                """, (fromDate, toDate, tuple(company)))
    result = request.env.cr.fetchall()
    # print(result)
    return {'data': result,
            'currency_symbol': request.env.company.currency_id.symbol}
