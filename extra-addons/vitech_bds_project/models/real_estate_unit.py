# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import AccessDenied


class RealEstateUnit(models.Model):
    _name = 'vitech.real.estate.unit'
    _inherit = ["mail.thread"]
    _description = 'Danh sách bảng hàng'
    _rec_name = 'code'

    name = fields.Char(string="Tên")  # xoa sau khi lam lai dashboard
    code = fields.Char(string='Mã căn', required=True, default=lambda self: _('Mã căn'))
    building = fields.Char(string="Toà nhà")  # xoa sau khi lam lai dashboard
    project_id = fields.Many2one('vitech.real.estate.project', required=True, string='Dự án',
                                 domain=lambda self: [('company_id', 'in', self.env.companies.ids)], )

    currency_id = fields.Many2one('res.currency', readonly=True, compute='_get_company_currency')
    symbol = fields.Char(string="Symbol",related="currency_id.symbol")
    price = fields.Monetary(required=True, currency_field='currency_id', string="Giá")  # xoa sau khi lam lai dashboard
    state = fields.Selection(selection=[('open', 'Đang mở'),
                                        ('locking_request', 'Yêu cầu Lock căn'),
                                        ('locked', 'Đã lock'),
                                        ('deposit_request', 'Yêu cầu cọc'),
                                        ('deposited', 'Đã cọc'),
                                        ('request_purchase', 'Yêu cầu lập hóa đơn'),
                                        ('purchased', 'Đã chốt'),
                                        ], string='Trạng thái', default='open')
    active = fields.Boolean(default=True)
    lock_ids = fields.One2many('vitech.real.estate.locking', 'unit_id', 'Lock căn')
    deposit_ids = fields.One2many('vitech.real.estate.deposit', 'unit_id', 'Cọc căn')
    invoice_ids = fields.One2many('vitech.real.estate.invoice', 'unit_id', 'Hóa đơn')
    lock_by = fields.Many2one('res.users', "Người lock căn", compute='_get_lock_by')
    lock_user = fields.Many2one('res.users', "Người lock căn", compute="_compute_lock_user", store=True)
    invoiced_by = fields.Many2one('res.users', "Người lập hóa đơn", compute='_get_invoiced_by')
    lock_expired = fields.Datetime("Hết hạn lock lúc", compute='_get_lock_expired')

    # defind field for shop house, villa, land
    land_area = fields.Integer(string="Diện tích đất (m2)", )
    construction_area = fields.Integer(string="Diện tích xây dựng (m2)", )
    number_of_floors = fields.Integer(string="Số tầng cao", )
    selling_price = fields.Monetary(string="Đơn giá bán đất", currency_field='currency_id')
    construction_price = fields.Monetary(string="Đơn giá xây dựng", currency_field='currency_id')
    selling_price_before_vat = fields.Monetary(string="Giá bán trước VAT", currency_field='currency_id')
    selling_price_include_vat = fields.Monetary(string="Giá bán bao gồm VAT", currency_field='currency_id')
    # defind field for department
    wall_center_area = fields.Integer(string="Diện tích tim tường (m2)", )
    navigable_area = fields.Integer(string="Diện tích thông thủy (m2)", )
    number_of_bedrooms = fields.Integer(string="Số phòng ngủ", )
    furniture_handover = fields.Char(string="Nội thất bàn giao", )
    selling_price_before_vat_and_maintenance_costs = fields.Monetary(string="Giá bán trước VAT & KPBT",
                                                                     currency_field='currency_id')
    selling_price_include_vat_and_maintenance_costs = fields.Monetary(string="Giá bán bao gồm VAT & KPBT",
                                                                      currency_field='currency_id')
    # defind field for residential_house
    address_residential = fields.Char(string="Địa chỉ (Tỉnh/TP, Quận/Huyện,...)",
                                      related='project_id.permanent_address')
    land_area_on_red_book = fields.Integer(string="Diện tích Đất trên Sổ đỏ", )
    actual_land_use_area = fields.Integer(string="Diện tích Đất sử  dụng trên thực tế")
    selling_price_residential = fields.Monetary(string="Đơn giá chào bán", currency_field='currency_id')
    estimated_commission = fields.Monetary(string='Hoa hồng dự kiến', currency_field='currency_id')

    # other
    direction = fields.Selection(selection=[('east', 'Hướng chính Đông'),
                                            ('northeast', 'Hướng Đông Bắc'),
                                            ('north', 'Hướng chính Bắc'),
                                            ('northwest', 'Hướng Tây Bắc'),
                                            ('west', 'Hướng chính Tây'),
                                            ('southwest', 'Hướng Tây Nam'),
                                            ('south', 'Hướng chính Nam '),
                                            ('southeast', 'Hướng Đông Nam.'),
                                            ], string='Hướng', default='east')
    discount_sales_policy = fields.Monetary(string="Chiết khấu CSBH", currency_field='currency_id')
    selling_price_before_vat_deducting_sales_policy = fields.Monetary(string="Giá bán trước VAT sau khi trừ KPBT",
                                                                      currency_field='currency_id',
                                                                      compute='_get_selling_price_before_vat_deducting_sales_policy')
    selling_price_include_vat_deducting_sales_policy = fields.Monetary(string="Giá bán bao gồm VAT sau khi trừ KPBT",
                                                                       currency_field='currency_id',
                                                                       compute='_get_selling_price_include_vat_deducting_sales_policy')
    attachment_ids = fields.Many2many(comodel_name='ir.attachment', string="Tệp đính kèm")
    # computed field
    can_lock = fields.Boolean(compute='_compute_locking')
    can_deposit = fields.Boolean(compute='_compute_deposit')
    can_open = fields.Boolean(compute='_compute_open')
    is_readonly = fields.Boolean(compute='_compute_is_readonly')
    company_id = fields.Many2one(comodel_name='res.company', related='project_id.company_id', string='Công ty')
    lock_count = fields.Integer(compute='_compute_lock_count', string="Số Lock")
    deposit_count = fields.Integer(compute='_compute_deposit_count', string="Số lượng cọc")
    invoice_count = fields.Integer(compute='_compute_invoice_count', string="Số hóa đơn")
    is_department = fields.Boolean(compute='_compute_is_department')
    is_residential = fields.Boolean(compute="_compute_is_residential")
    active = fields.Boolean(string="Active", default=True)

    @api.depends("lock_by")
    def _compute_lock_user(self):
        for record in self:
            record.lock_user = record.lock_by

    @api.depends('project_id')
    def _compute_is_department(self):
        for unit in self:
            unit.is_department = unit.project_id.type in ['department']

    @api.depends('project_id')
    def _compute_is_residential(self):
        for unit in self:
            unit.is_residential = unit.project_id.type in ['residential_house']

    def _get_selling_price_before_vat_deducting_sales_policy(self):
        for unit in self:
            discount = unit.discount_sales_policy
            if not discount:
                discount = 0
            unit.selling_price_before_vat_deducting_sales_policy = unit.selling_price_before_vat - discount

    def _get_selling_price_include_vat_deducting_sales_policy(self):
        for unit in self:
            discount = unit.discount_sales_policy
            if not discount:
                discount = 0
            unit.selling_price_include_vat_deducting_sales_policy = unit.selling_price_before_vat - discount

    def _compute_lock_count(self):
        for record in self:
            record.lock_count = record.lock_ids.search_count([('unit_id', '=', record.id)])

    def action_open_lock(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Lock',
            'res_model': 'vitech.real.estate.locking',
            'domain': [('unit_id', '=', self.id)],
            'context': {'default_unit_id': self.id, 'company_ids': self.env.companies.ids},
            'view_mode': 'tree,form',
            'target': 'current',
        }

    def _compute_deposit_count(self):
        for record in self:
            record.deposit_count = record.deposit_ids.search_count([('unit_id', '=', record.id)])

    def action_open_deposit(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Cọc căn',
            'res_model': 'vitech.real.estate.deposit',
            'domain': [('unit_id', '=', self.id)],
            'context': {'default_unit_id': self.id},
            'view_mode': 'tree,form',
            'target': 'current',
        }

    def _compute_invoice_count(self):
        for record in self:
            record.invoice_count = record.invoice_ids.search_count([('unit_id', '=', record.id)])

    def action_open_invoice(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Hóa đơn',
            'res_model': 'vitech.real.estate.invoice',
            'domain': [('unit_id', '=', self.id)],
            'context': {'default_unit_id': self.id},
            'view_mode': 'tree,form',
            'target': 'current',
        }

    def _compute_is_readonly(self):
        for record in self:
            record.is_readonly = not self.env.user.has_group('vitech_real_estate_core.real_estate_group_admin')

    def _get_lock_expired(self):
        self = self.sudo()
        for unit in self:
            if unit.lock_ids:
                unit.lock_expired = unit.lock_ids.filtered(lambda l: l.state == 'pending').expired_time
            else:
                unit.lock_expired = False

    def _get_lock_by(self):
        self = self.sudo()
        for unit in self:
            create_lock_by = set(
                unit.lock_ids.filtered(lambda l: l.state in ('pending', 'expired', 'approved')).create_uid)
            if create_lock_by:
                unit.lock_by = list(create_lock_by)[0]
            else:
                unit.lock_by = False

    def _get_invoiced_by(self):
        self = self.sudo()
        for unit in self:
            create_invoice_by = set(unit.invoice_ids.filtered(lambda l: l.state in ('pending', 'approved')).create_uid)
            if create_invoice_by:
                unit.invoiced_by = list(create_invoice_by)[0]
            else:
                unit.invoiced_by = False

    def _compute_open(self):
        self = self.sudo()
        for rec in self:
            rec.can_open = (
                    (rec.id) and (
                    rec.state not in ['open', 'deposit_request', 'deposited', 'request_purchase', 'purchased']))

    def _compute_locking(self):
        self = self.sudo()
        for rec in self:
            approved_not_owner_locks = rec.lock_ids.search(
                [('unit_id', '=', rec.id), ('create_uid', '!=', self.env.user.id),
                 ('state', 'not in', ('rejected', 'expired'))],
                limit=1)
            for _ in approved_not_owner_locks:
                rec.can_lock = False
                rec.can_deposit = False
                return
            rec.can_lock = ((rec.id) and (rec.state == 'open'))

    def _compute_deposit(self):
        self = self.sudo()
        for rec in self:
            approved_not_owner_deposits = rec.deposit_ids.search(
                [('unit_id', '=', rec.id), ('create_uid', '!=', self.env.user.id), ('state', '!=', 'rejected')],
                limit=1)
            for _ in approved_not_owner_deposits:
                rec.can_deposit = False
                rec.can_lock = False
                return
            rec.can_deposit = ((rec.id) and (rec.state == 'locked'))

    @api.model
    def create(self, vals):
        if vals.get('code', _('Mã căn')) == _('Mã căn'):
            vals['code'] = self.env['ir.sequence'].next_by_code(
                'vitech.real.estate.unit.code') or _('New')
        res = super(RealEstateUnit, self).create(vals)
        if res.attachment_ids:
            res.attachment_ids.write({'res_model': self._name, 'res_id': res.id})
        notification = self.env['vitech.real.estate.notification'].contructor_notification(name='Unit',
                                                                                           body='Đã tạo Unit: ' + res.code,
                                                                                           model_id=self._name,
                                                                                           view_type='form',
                                                                                           view_ref='vitech_bds_project.view_real_estate_unit_form',
                                                                                           date_time=res.create_date,
                                                                                           display_name='Thông báo sản phẩm',
                                                                                           icon_src='/vitech_notification/static/img/department.svg',
                                                                                           is_muted=False,
                                                                                           is_read=False, is_hide=False,
                                                                                           user_id=self.env.user.id,
                                                                                           type_display='unit',
                                                                                           record_id=res.id)
        self.env['vitech.real.estate.notification'].create(notification)
        return res

    def _get_company_currency(self):
        for partner in self:
            partner.currency_id = self.sudo().env.ref('base.main_company').currency_id

    def request_locking(self):
        for unit in self:
            return {
                'type': 'ir.actions.act_window',
                'name': 'Lock căn',
                'res_model': 'vitech.real.estate.locking',
                'domain': [('unit_id', '=', unit.id)],
                'context': {'default_unit_id': unit.id, 'hide_header': True},
                'view_mode': 'form',
                'target': 'new',
            }

    def open(self):
        for unit in self:
            if unit.can_open:
                for locking in unit.lock_ids:
                    if locking.state == 'pending':
                        notification = self.env['vitech.real.estate.notification'].contructor_notification(name='Unit',
                                                                                                           body='Đã mở lock căn ' + unit.code + ": " + locking.code,
                                                                                                           model_id=unit._name,
                                                                                                           view_type='form',
                                                                                                           view_ref='vitech_bds_project.view_real_estate_unit_form',
                                                                                                           date_time=fields.Datetime.now(),
                                                                                                           display_name='Thông báo sản phẩm',
                                                                                                           icon_src='/vitech_notification/static/img/department.svg',
                                                                                                           is_muted=False,
                                                                                                           is_read=False,
                                                                                                           is_hide=False,
                                                                                                           user_id=unit.create_uid.id,
                                                                                                           type_display='unit',
                                                                                                           record_id=unit.id)
                        self.env['vitech.real.estate.notification'].create(notification)
                        locking.unlink()

    def request_deposit(self):
        for unit in self:
            lock = unit.lock_ids.filtered(lambda l: l.state in ('approved', 'pending')) if len(
                unit.lock_ids.filtered(lambda l: l.state in ('approved', 'pending'))) > 0 else False

            return {
                'type': 'ir.actions.act_window',
                'name': 'Cọc căn',
                'res_model': 'vitech.real.estate.deposit',
                'domain': [('unit_id', '=', unit.id)],
                'context': {'default_unit_id': unit.id, 'default_customer_id': lock.customer_id.id, 'hide_header': True,
                            'call_from_unit': True},
                'view_mode': 'form',
                'target': 'new',
            }

    def request_purchase(self):
        for unit in self:
            lock = unit.lock_ids.filtered(lambda l: l.state in ('approved', 'pending')) if len(
                unit.lock_ids.filtered(lambda l: l.state in ('approved', 'pending'))) > 0 else False
            if not lock:
                lock = unit.deposit_ids.filtered(lambda d: d.state in ('approved', 'pending')) if len(
                    unit.deposit_ids.filtered(lambda d: d.state in ('approved', 'pending'))) > 0 else False
            return {
                'type': 'ir.actions.act_window',
                'name': 'Cọc căn',
                'res_model': 'vitech.real.estate.invoice',
                'domain': [('unit_id', '=', unit.id)],
                'context': {'default_unit_id': unit.id, 'default_customer_id': lock.customer_id.id if lock else None,
                            'hide_header': True,
                            'call_from_unit': True},
                'view_mode': 'form',
                'target': 'new',
            }

    # @api.model
    # def search(self, domain, offset=0, limit=None, order=None):
    #   user = self.env.user
    #   context = self._context
    #   team_id = user.team_id.id
    #   view_id = context.get('view_id')
    #   if view_id == 'action_real_estate_unit':
    #     if not user.has_group('vitech_real_estate_core.real_estate_group_sale'):
    #       raise AccessDenied("Bạn không có quyền truy cập")
    #     # domain.append(('share', '=', False))
    #     if user.has_group('vitech_real_estate_core.real_estate_group_sale'):
    #       companies = self.env.companies
    #       if companies:
    #         domain.append(('company_id', 'in', companies.ids))
    #       else:
    #         domain.append(('id', '=', False))
    #
    #   return super(RealEstateUnit, self).search(domain, offset, limit, order)

    def read(self, fields=None, load='_classic_read'):
        user = self.env.user
        context = self._context
        view_id = context.get('view_id')
        if view_id == 'action_real_estate_unit' and self.ids:
            if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
                raise AccessDenied("Bạn không có quyền truy cập")
            if user.has_group('vitech_real_estate_core.real_estate_group_admin'):
                companies = self.env.companies
                if companies:
                    self_filtered = self.filtered(lambda p: p.company_id.id in companies.ids)
                    # if not self_filtered.exists():
                    #   raise AccessDenied("No records found or they might have been deleted.")
                    self = self_filtered
                    # self = self.env['res.users'].search([('team_id', 'in', teams.ids)])
                else:
                    raise AccessDenied("Bạn không có quyền truy cập")
            elif user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
                companies = self.env.companies
                if companies:
                    self_filtered = self.filtered(lambda p: p.company_id.id in companies.ids)
                    # if not self_filtered.exists():
                    #   raise AccessDenied("No records found or they might have been deleted.")
                    self = self_filtered
                else:
                    raise AccessDenied("Bạn không có quyền truy cập")
            else:
                raise AccessDenied("Bạn không có quyền truy cập")

        try:
            result = super(RealEstateUnit, self).read(fields=fields, load=load)
        except Exception as e:
            print(f"Error during read: {e}")
            raise

        return result

    @api.model
    def _read_group(self, domain, groupby=(), aggregates=(), having=(), offset=0, limit=None, order=None):
        user = self.env.user
        context = self._context
        team_id = user.team_id.id
        view_id = context.get('view_id')
        if view_id == 'action_real_estate_unit':
            if not user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
                raise AccessDenied("Bạn không có quyền truy cập")
            # domain.append(('share', '=', False))
            if user.has_group('vitech_real_estate_core.real_estate_group_marketing'):
                companies = self.env.companies
                if companies:
                    domain.append(('company_id', 'in', companies.ids))
                else:
                    domain.append(('id', '=', False))

        return super(RealEstateUnit, self)._read_group(domain=domain, groupby=groupby, aggregates=aggregates,
                                                       having=having,
                                                       offset=offset, limit=limit, order=order)

    def action_open_project_card(self):
        self.ensure_one()
        return {
            'name': "Project Fro View",
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'views': [(False, 'form')],
            'res_model': 'vitech.real.estate.unit',
            'res_id': self.id,
            'target': 'current',
        }

    def get_formview_id(self):
        return self.env.ref('vitech_bds_project.vitech_real_estate_unit_list_tree').id

    def get_form_view_id(self,ids):
        self.ensure_one()
        print(ids)
        return {
            'name': "Project List View",
            'type': 'ir.actions.act_window',
            'view_mode': 'list',
            'views': [(self.env.ref('vitech_bds_project.vitech_real_estate_unit_list_tree').id, 'list'),(False, 'form')],
            'res_model': 'vitech.real.estate.unit',
            'domain': [('project_id', 'in', ids),('company_id', 'in', self.env.company.id)],
            'target': 'current',
        }

    def add_unit_to_carts(self):
        if self.id:
            self.env['vitech.real.estate.cart.list'].create({
                'cart_id': self.env.user.id,
                'unit_id': self.id,
                'user_id': self.env.user.id,
            })