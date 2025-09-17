# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from collections import defaultdict
from odoo.exceptions import AccessError, AccessDenied, ValidationError, UserError
import re
import random

ADDRESS_FIELDS = ('home_number', 'ward_id', 'district_id', 'province_id')


class ResPartner(models.Model):
    _name = "res.partner"
    _inherit = ['res.partner', "mail.thread", "mail.activity.mixin"]
    _description = 'Khách hàng'

    code = fields.Char(string='Mã khách hàng', required=True,
                       readonly=True, default=lambda self: _('Mã khách hàng'))
    last_name_and_middle_name = fields.Char(string='Họ và tên lót')
    full_name = fields.Char(string='Họ và tên', compute='_compute_full_name')
    date_of_birth = fields.Date(string="Ngày sinh")
    gender = fields.Selection(selection=[('male', 'Nam'),
                                         ('female', 'Nữ'),
                                         ('other', 'Khác')], string='Giới tính')
    nationality_id = fields.Many2one('res.country', 'Quốc tịch')
    id_card_number = fields.Char(string="CMND/CCCD")
    id_card_number_issuance_date = fields.Date(string='Ngày cấp CMND/CCCD')
    id_card_number_issuance_location_id = fields.Many2one('vitech.vietnam.provinces', 'Nơi cấp CMND/CCCD')
    passport = fields.Char(string='Hộ chiếu')
    passport_issuance_date = fields.Date(string='Ngày cấp hộ chiếu')
    passport_issuance_location_id = fields.Many2one('vitech.vietnam.provinces', 'Nơi cấp hộ chiếu')
    permanent_address = fields.Char('Địa chỉ thường trú', compute='_compute_permanent_address')
    province_id = fields.Many2one('vitech.vietnam.provinces', 'Tỉnh/Thành')
    district_id = fields.Many2one('vitech.vietnam.districts', 'Quận/Huyện')
    ward_id = fields.Many2one('vitech.vietnam.wards', 'Phường/Xã')
    home_number = fields.Char(string='Số nhà')
    director_id = fields.Many2one(
        'res.users', string='Giám đốc sở hữu')
    invoice_ids = fields.One2many('vitech.real.estate.invoice', 'unit_id', 'Hóa đơn')

    invoice_count = fields.Integer(compute='_compute_invoice_count', string="Số hóa đơn")
    interest_projects_ids = fields.Many2many(comodel_name='vitech.real.estate.project',
                                             relation='projects_interest_by_partner', column1='partner_id',
                                             column2='project_id', string="Dự án quan tâm")

    auto_share_contact = fields.Boolean("Tư động chia data cho sale", default=True)
    is_show = fields.Boolean(string='Show more', default=False)

    def _compute_invoice_count(self):
        for record in self:
            record.invoice_count = record.invoice_ids.search_count([('customer_id', '=', record.id)])
            # record.invoice_count = 1

    def action_open_invoice(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Danh sách hóa đơn',
            'res_model': 'vitech.real.estate.invoice',
            'domain': [('customer_id', '=', self.id)],
            'context': {'default_customer_id': self.id},
            'view_mode': 'tree,form',
            'target': 'current',
        }

    status = fields.Selection([
        ('new', 'Mới'),
        ('meet', 'Đã gặp'),
        ('demand', 'Nhu cầu'),
        ('prepare', 'Chuẩn bị mua'),
        ('purchased', 'Chốt'),
    ], string='Status', default='new')

    priority_contact_bds = fields.Selection([
        ('0', 'Very Low'),
        ('1', 'Low'),
        ('2', 'Normal'),
        ('3', 'High'),
        ('4', 'Very High'),
        ('5', 'Highest')
    ], string='Priority', default='1')

    calc_user_id = fields.Many2one(
        'res.users', string='Nhân viên bán hàng',
        domain=lambda self: self._filter_saler_domain(),
        compute='_calc_user_id', inverse='_inverse_user_id', search='_search_user_id')
    company_id = fields.Many2one(comodel_name='res.company', default=lambda self: self.env.company,
                                 domain=lambda self: [('id', 'in', self.env.companies.ids)], string='Công ty')

    @api.constrains('calc_user_id')
    def _constraint_director_by_sale(self):
        for partner in self:
            if partner.calc_user_id:
                if partner.calc_user_id.team_id and self.env.user.team_id.leader_id == partner.calc_user_id.team_id.leader_id:
                    partner.director_id = partner.calc_user_id.team_id.leader_id
                # else:
                #   raise AccessDenied("Nhân viên chưa vào team, Bạn phải chuyển liên hệ cho giám đốc sale trước!")

    # @api.depends('company_id')
    # def _compute_company_compute(self):
    #   user = self.env.user
    #   salers = self._get_list_saler()
    #   domain = [('share', '=', False)]
    #   team = self.env['vitech.real.estate.team'].search([('branch_id', '=', self.company_id.id)])
    #   if not user.has_group('vitech_real_estate_core.real_estate_group_admin'):
    #     team_leaded = self.env.user.get_team_id_leaded()
    #     if team_leaded:
    #       domain.append(('team_id', '=', team_leaded.id))
    #     else:
    #       domain.append(('id', '=', False))
    #   domain.append(('id', 'in', salers.ids))
    #   domain.append(('team_id', 'in', team.ids))
    #   return {
    #     'domain': {
    #       'calc_user_id': [('id', 'in', salers.search(domain).ids)],
    #     }
    #   }

    # @api.onchange('company_id')
    # def _compute_company_domain(self):
    #   user = self.env.user
    #   salers = self._get_list_saler()
    #   domain = [('share', '=', False)]
    #   team = self.env['vitech.real.estate.team'].search([('branch_id','=',self.company_id.id)])
    #   if not user.has_group('vitech_real_estate_core.real_estate_group_admin'):
    #     team_leaded = self.env.user.get_team_id_leaded()
    #     if team_leaded:
    #       domain.append(('team_id', '=', team_leaded.id))
    #     else:
    #       domain.append(('id', '=', False))
    #   domain.append(('id', 'in', salers.ids))
    #   domain.append(('team_id','in',team.ids))
    #   return {
    #     'domain': {
    #       'calc_user_id': [('id', 'in', salers.search(domain).ids)],
    #     }
    #   }

    @api.depends('user_id')
    def _calc_user_id(self):
        for team in self:
            team.calc_user_id = team.user_id

    def _inverse_user_id(self):
        for team in self:
            team.user_id = team.calc_user_id

    def _search_user_id(self, operator, value):
        return [('user_id', operator, value)]

    @api.model
    def _filter_saler_domain(self):
        user = self.env.user
        salers = self._get_list_saler()
        domain = [('share', '=', False)]
        if not user.has_group('vitech_real_estate_core.real_estate_group_admin'):
            team_leaded = self.env.user.get_team_id_leaded()
            if team_leaded:
                domain.append(('team_id', '=', team_leaded.id))
            else:
                domain.append(('id', '=', False))
        domain.append(('id', 'in', salers.ids))
        return [('id', 'in', salers.search(domain).ids), ('team_id', '!=', False)]

    def read(self, fields=None, load='_classic_read'):
        user = self.env.user
        # raise AccessError("You do not have access to this record.")
        if len(self) == 1:
            if not user.has_group('vitech_real_estate_core.real_estate_group_admin'):

                if user.id not in [self.create_uid.id, self.user_id.id, self.director_id.id, user.id]:
                    raise AccessError("You do not have access to this record.")
        else:
            self = self.filtered(
                lambda r: self._filter_owner(r)
            )

        user = self.env.user
        context = self._context
        view_id = context.get('view_id')
        if view_id == 'contacts.action_contacts' and self.ids:
            if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
                raise AccessDenied("Bạn không có quyền truy cập")
            if user.has_group('vitech_real_estate_core.real_estate_group_admin'):
                companies = self.env.companies
                if companies:
                    self = self.filtered(lambda p: p.company_id.id in companies.ids)
                    # self = self.env['res.users'].search([('team_id', 'in', teams.ids)])
                else:
                    raise AccessDenied("Bạn không có quyền truy cập")
            elif user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
                companies = self.env.companies
                if companies:
                    self = self.filtered(lambda p: (p.company_id.id in companies.ids))
                else:
                    raise AccessDenied("Bạn không có quyền truy cập")
            else:
                raise AccessDenied("Bạn không có quyền truy cập")
        result = super(ResPartner, self).read(fields=fields, load=load)

        return result

    @api.model
    def _filter_owner(self, record):
        user = self.env.user
        result = not record.user_ids
        if not user.has_group('vitech_real_estate_core.real_estate_group_admin') and not user._is_mkt():
            result = result and (record.create_uid == user or record.user_id == user or record.director_id == user)
        return result

    @api.model
    def search(self, domain, offset=0, limit=None, order=None):
        # user = self.env.user
        # domain += [('user_ids', '=', False)]
        # if not user.has_group('vitech_real_estate_core.real_estate_group_admin'):
        #   domain += ['|', '|', ('create_uid', '=', user.id), ('user_id', '=', user.id), ('director_id', '=', user.id),
        #              ('user_ids', '=', False)]

        result = super(ResPartner, self).search(domain, offset, limit, order)
        return result

    def _compute_full_name(self):
        for record in self:
            record.full_name = (record.last_name_and_middle_name or "") + (
                " " if (record.last_name_and_middle_name and record.name) else "") + (record.name or "");

    @api.depends('home_number', 'ward_id', 'district_id', 'province_id')
    def _compute_permanent_address(self):
        for record in self:
            record.permanent_address = record._display_address()

    @api.model
    def create(self, vals):
        if vals.get('code', _('Mã khách hàng')) == _('Mã khách hàng'):
            vals['code'] = self.env['ir.sequence'].next_by_code(
                'res.partner.code') or _('New')
        saler = self._get_saler_to_share()
        # if self._check_auto_share_to_sale() and saler:
        # print(vals.get('auto_share_contact'))
        if vals.get('auto_share_contact') and vals['auto_share_contact'] and saler:
            # print(saler.name)
            vals['user_id'] = saler.id
            vals['director_id'] = saler.team_id.leader_id.id
            saler.write({'current_contact_share': saler.current_contact_share + 1})
        if self.env.user._is_saler():
            vals['user_id'] = self.env.user.id
        res = super(ResPartner, self).create(vals)
        if res.is_company:
            res.company_id = False

        if self._context.get('view_id') == 'contacts.action_contacts' and vals.get('auto_share_contact') and vals[
            'auto_share_contact'] and saler:
            notification_auto_share_sale = self.env['vitech.real.estate.notification'].contructor_notification(
                name='Contact',
                body='Khách hàng ' + res.full_name + " đã được share cho bạn!",
                model_id=res._name,
                view_type='form',
                view_ref='base.view_partner_form',
                date_time=res.create_date,
                display_name='Thông báo khách hàng',
                icon_src='/vitech_notification/static/img/contact.svg',
                is_muted=False,
                is_read=False,
                is_hide=False,
                user_id=saler.id,
                type_display='contact',
                record_id=res.id)
            notification_auto_share_sale_record = self.env['vitech.real.estate.notification'].create(
                notification_auto_share_sale)
            notification_auto_share_sale_for_creater = self.env[
                'vitech.real.estate.notification'].contructor_notification(
                name='Contact',
                body='Khách hàng ' + res.full_name + " đã được share cho " + saler.name + "!",
                model_id=res._name,
                view_type='form',
                view_ref='base.view_partner_form',
                date_time=res.create_date,
                display_name='Thông báo khách hàng',
                icon_src='/vitech_notification/static/img/contact.svg',
                is_muted=False,
                is_read=False,
                is_hide=False,
                user_id=self.env.user.id,
                type_display='contact',
                record_id=res.id)
            notification_auto_share_sale_record_for_creater = self.env['vitech.real.estate.notification'].create(
                notification_auto_share_sale_for_creater)
        if self._context.get('view_id') == 'contacts.action_contacts':
            notification = self.env['vitech.real.estate.notification'].contructor_notification(name='Contact',
                                                                                               body='Khách hàng ' + res.full_name + " đã được tạo!",
                                                                                               model_id=res._name,
                                                                                               view_type='form',
                                                                                               view_ref='base.view_partner_form',
                                                                                               date_time=res.create_date,
                                                                                               display_name='Thông báo khách hàng',
                                                                                               icon_src='/vitech_notification/static/img/contact.svg',
                                                                                               is_muted=False,
                                                                                               is_read=False,
                                                                                               is_hide=False,
                                                                                               user_id=self.env.user.id,
                                                                                               type_display='contact',
                                                                                               record_id=res.id)
            self.env['vitech.real.estate.notification'].create(notification)
        return res

    def write(self, vals):
        if vals.get('calc_user_id') and vals.get('calc_user_id') != self.calc_user_id.id:
            user = self.env['vitech.real.estate.team'].browse(vals['calc_user_id'])
            notification = self.env['vitech.real.estate.notification'].contructor_notification(name='User',
                                                                                               body='Khách hàng ' + self.full_name + " đã được thêm cho bạn!",
                                                                                               model_id=self._name,
                                                                                               view_type='form',
                                                                                               view_ref='base.view_partner_form',
                                                                                               date_time=fields.Datetime.now(),
                                                                                               display_name='Thông báo người dùng',
                                                                                               icon_src='/vitech_notification/static/img/employee.svg',
                                                                                               is_muted=False,
                                                                                               is_read=False,
                                                                                               is_hide=False,
                                                                                               user_id=user.id,
                                                                                               type_display='user',
                                                                                               record_id=self.id)
            self.env['vitech.real.estate.notification'].create(notification)
        res = super().write(vals)
        return res

    @api.model
    def _check_auto_share_to_sale(self):
        self = self.sudo()
        auto_share = True if self.env['ir.config_parameter'].get_param(
            'vitech_bds_contact.auto_share_contact',
            default='True') == 'True' else False
        return auto_share

    # @api.model
    # def _is_saler(self):
    #   user = self.env.user
    #   return user.has_group('vitech_real_estate_core.real_estate_group_sale') and not user.has_group(
    #     'vitech_real_estate_core.real_estate_group_admin')
    #
    # @api.model
    # def _is_mkt(self):
    #   user = self.env.user
    #   return user.has_group('vitech_real_estate_core.real_estate_group_marketing') and not user.has_group(
    #     'vitech_real_estate_core.real_estate_group_sale')

    @api.model
    def _get_saler_to_share(self):
        self = self.sudo()
        if self.env.user._is_mkt():
            # salers = self._get_list_saler().sorted(key=lambda s: s.current_contact_share,
            #                                        reverse=False)
            salers = self.get_sale_for_share()
            if len(salers) > 0:
                return salers[0]

    def get_random_group_sale(self):
        rd_point = random.randint(1, 100)
        # print('random1', rd_point)
        salers = self._get_list_saler()
        if 1 <= rd_point <= 50:
            res = salers.filtered(lambda s: 4.5 <= s.average <= 5)
            if res:
                return salers.filtered(lambda s: 4.5 <= s.average <= 5)
        if 1 <= rd_point <= 80:
            res = salers.filtered(lambda s: 4 <= s.average <= 4.5)
            if res:
                return salers.filtered(lambda s: 4 <= s.average <= 4.5)
        if 1 <= rd_point <= 93:
            res = salers.filtered(lambda s: 3.5 <= s.average <= 4)
            if res:
                return salers.filtered(lambda s: 3.5 <= s.average <= 4)
        if 1 <= rd_point <= 100:
            res = salers.filtered(lambda s: 3 <= s.average <= 3.5)
            if res:
                return salers.filtered(lambda s: 3 <= s.average <= 3.5)
        else:
            return False

    def get_sale_for_share(self):
        salers = self.get_random_group_sale()
        list_salers = False
        if salers:
            min_contact_sale = min(salers, key=lambda s: s.current_contact_share)
            # print('min', min_contact_sale)
            list_salers = salers.filtered(lambda s: s.current_contact_share == min_contact_sale.current_contact_share)
        if list_salers:
            # print(list_salers)
            rd_point = random.randint(1, len(list_salers))
            return list_salers[rd_point - 1]
        return []

    def share_contact_for_sale(self):
        for record in self:
            if not self.env.user._is_mkt():
                raise UserError("Bạn không phải là marketing để sử dụng chức năng này!")
            saler = record._get_saler_to_share()
            if saler:
                record.user_id = saler.id
                record.director_id = saler.team_id.leader_id.id
                saler.write({'current_contact_share': saler.current_contact_share + 1})
            else:
                raise UserError("Sale không đủ điểm để chia.")

    @api.model
    def _get_list_saler(self):
        user = self.env.user
        saler_up = self.env.ref('vitech_real_estate_core.real_estate_group_sale').users
        director_up = self.env.ref('vitech_real_estate_core.real_estate_group_sale_director').users
        if user.has_group('vitech_real_estate_core.real_estate_group_general'):
            salers = saler_up.filtered(
                lambda s: (s.id not in director_up.ids) and (s.company_id.id in self.env.companies.ids))
        else:
            salers = saler_up.filtered(
                lambda s: (s.id not in director_up.ids) and (s.company_id.id == self.env.company.id))
        return salers

    @api.onchange('province_id')
    def _onchange_province_id(self):
        if self.province_id and self.province_id != self.district_id.province_id:
            self.district_id = False
            self.ward_id = False

    @api.onchange('district_id')
    def _onchange_district_id(self):
        if self.district_id and self.district_id != self.ward_id.district_id:
            self.ward_id = False
        if self.district_id.province_id:
            self.province_id = self.district_id.province_id

    @api.onchange('ward_id')
    def _onchange_ward_id(self):
        if self.ward_id.district_id:
            self.district_id = self.ward_id.district_id

    def _prepare_display_address(self, without_company=False):
        # get the information that will be injected into the display format
        # get the address format
        address_format = self._get_address_format()
        args = defaultdict(str, {
            'home_number': self.home_number or '',
            'ward_name': (self.ward_id.name or ''),
            'district_name': self.district_id.name or '',
            'province_name': self.province_id.name or '',
        })
        for field in self._formatting_address_fields():
            args[field] = getattr(self, field) or ''
        return address_format, args

    @api.model
    def _get_address_format(self):
        return f"%(home_number)s\n%(ward_name)s{', ' if self.ward_id.name else ''} %(district_name)s \n%(province_name)s"

    @api.model
    def _read_group(self, domain, groupby=(), aggregates=(), having=(), offset=0, limit=None, order=None):
        user = self.env.user
        context = self._context
        team_id = user.team_id.id
        view_id = context.get('view_id')
        if view_id == 'contacts.action_contacts':
            if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
                raise AccessDenied("Bạn không có quyền truy cập")
            # domain.append(('share', '=', False))
            if user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
                companies = self.env.companies
                if companies:
                    domain.append(('company_id', 'in', companies.ids))
                else:
                    domain.append(('id', '=', False))

        return super(ResPartner, self)._read_group(domain=domain, groupby=groupby, aggregates=aggregates, having=having,
                                                   offset=offset, limit=limit, order=order)

    @api.constrains('phone')
    def _check_hotline(self):
        for record in self:
            if record.phone:
                if not re.match(r'^\d+$', record.phone):
                    raise ValidationError("Số điện thoại phải chỉ bao gồm chữ số.")
                if len(record.phone) != 10:
                    raise ValidationError("Số điện thoại phải có đúng 10 chữ số.")
                if not re.match(r'^0[3|7|8|9]\d{8}$', record.phone):
                    raise ValidationError("Số điện thoại không hợp lệ. Nó phải bắt đầu bằng 03, 07, 08, hoặc 09.")

    @api.constrains('mobile')
    def _check_mobile(self):
        for record in self:
            if record.mobile:
                if not re.match(r'^\d+$', record.mobile):
                    raise ValidationError("Số di động phải chỉ bao gồm chữ số.")
                if len(record.mobile) != 10:
                    raise ValidationError("Số di động phải có đúng 10 chữ số.")
                if not re.match(r'^0[3|7|8|9]\d{8}$', record.mobile):
                    raise ValidationError("Số di động không hợp lệ. Nó phải bắt đầu bằng 03, 07, 08, hoặc 09.")

    def action_save_record(self):
        self.write({})

        # Trả về một thông báo xác nhận cho người dùng
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Lưu thành công!',
                'message': 'Dữ liệu đã được lưu.',
                'type': 'success',
                'sticky': False,
            }
        }

    def action_delete_record(self):
        # Xác nhận trước khi xóa
        if self:
            self.unlink()
            # Điều hướng trở về tree view
            return {
                'type': 'ir.actions.act_window',
                'name': 'Quay lại danh sách',
                'res_model': 'res.partner',
                'view_mode': 'tree,form',
                'view_type': 'form',
                'target': 'current',
            }
        else:
            raise UserError("Không thể xóa bản ghi.")

    def show_more(self):
        self.is_show = True
        return True
