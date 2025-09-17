from odoo import models, fields, tools


class RealEstateDepositStatistics(models.Model):
    _name = 'vitech.real.estate.deposit.statistics'
    _description = 'Thống kê cọc căn hộ'
    _auto = False

    project_id = fields.Many2one('vitech.real.estate.project', string='Dự án', readonly=True)
    project_name = fields.Char(string='Tên Dự án', readonly=True)
    date = fields.Date(string='Ngày', readonly=True)
    approved_count = fields.Integer(string='Số lượng căn đã cọc', readonly=True)
    pending_count = fields.Integer(string='Số lượng căn chờ duyệt', readonly=True)
    rejected_count = fields.Integer(string='Số lượng căn bị từ chối', readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    p.id AS project_id,
                    p.name AS project_name,
                    DATE_TRUNC('day', d.create_date) AS date,
                    COUNT(CASE WHEN d.state = 'approved' THEN 1 END) AS approved_count,
                    COUNT(CASE WHEN d.state = 'pending' THEN 1 END) AS pending_count,
                    COUNT(CASE WHEN d.state = 'rejected' THEN 1 END) AS rejected_count,
                    ROW_NUMBER() OVER() AS id
                FROM
                    vitech_real_estate_deposit d
                JOIN
                    vitech_real_estate_project p ON d.project_id = p.id
                GROUP BY
                    p.id, p.name, DATE_TRUNC('day', d.create_date)
            )""" % (self._table,))
