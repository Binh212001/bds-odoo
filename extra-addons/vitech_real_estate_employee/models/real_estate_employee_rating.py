# -*- coding: utf-8 -*-

from odoo import models, fields, api


class RealEstateUser(models.Model):
  _name = 'employee.rating'
  _description = 'Employee Rating'
  rating_hard_work = fields.Selection([
    ('0', 'Very Low'),
    ('1', 'Low'),
    ('2', 'Normal'),
    ('3', 'High'),
    ('4', 'Very High'),
    ('5', 'Highest')
  ], string='Đánh giá độ chăm chỉ', default='0')
  rating_quality_work = fields.Selection([
    ('0', 'Very Low'),
    ('1', 'Low'),
    ('2', 'Normal'),
    ('3', 'High'),
    ('4', 'Very High'),
    ('5', 'Highest')
  ], string='Đánh giá hiệu quả công việc', default='0')

  frequent_contact_share = fields.Integer(string='Số lượng khách hàng tối đa mỗi lượt chia sẻ', default=0)
  current_contact_share = fields.Integer(string='Số lượng khách hàng được chia sẻ tại lượt hiện tại', default=0)
  average = fields.Float(string="Điểm đánh giá trung bình", digits=(2, 1), compute='_compute_average')

  def _compute_average(self):
    for rec in self:
      rec.average = (int(rec.rating_hard_work) + int(rec.rating_quality_work)) / 2
