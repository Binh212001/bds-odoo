from odoo import models, fields, api, tools


class PartnerDashboard(models.Model):
    _name = 'partner.dashboard'
    _description = 'Partner Dashboard'
    _auto = False

    user_id = fields.Many2one('res.users', string='User')
    total_contacts = fields.Integer(string='Total Contacts')
    new_contacts = fields.Integer(string='New Contacts')
    not_finalized_contacts = fields.Integer(string='Not Finalized Contacts')
    finalized_contacts = fields.Integer(string='Finalized Contacts')

    def init(self):
        tools.drop_view_if_exists(self._cr, 'partner_dashboard')
        self._cr.execute(f"""
            CREATE OR REPLACE VIEW partner_dashboard AS (
                SELECT
                    row_number() OVER() AS id,
                    ru.id AS user_id,
                    COUNT(rp.id) AS total_contacts,
                    COUNT(CASE WHEN rp.status = 'new' THEN 1 END) AS new_contacts,
                    COUNT(CASE WHEN rp.status = 'not_finalized' THEN 1 END) AS not_finalized_contacts,
                    COUNT(CASE WHEN rp.status = 'finalized' THEN 1 END) AS finalized_contacts
                FROM
                    res_users ru
                LEFT JOIN
                    res_partner rp ON rp.create_uid = ru.id
                LEFT JOIN
                    res_groups_users_rel g ON g.uid = ru.id
                LEFT JOIN
                    res_groups rg ON rg.id = g.gid
                WHERE
                    rg.name->>'en_US' = 'Sale'
                    AND ru.id != 1
                    AND ru.id != 2
                GROUP BY
                    ru.id
            )
        """)

    @api.model
    def get_top_contact(self):
        self._cr.execute(f"""
                    select rp.id,rp.name,rp.phone,rp.email,sum(iv.price) as total_price from res_partner as rp
                    right join vitech_real_estate_invoice as iv on rp.id = iv.customer_id
                    where 
                    rp.is_company = false 
                    and iv.state = 'approved'
                    group by rp.id
                    order by sum(iv.price) desc
                """)
        result = self.env.cr.fetchall()
        print(result)
        return result


