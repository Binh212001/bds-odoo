from odoo import models, fields, api


class AutoShareCustomer(models.Model):
    _name = 'share.customers'

    auto_share_customers = fields.Boolean(string='Auto Share Customers', default=False)


class ResUsers(models.Model):
    _inherit = 'res.users'

    @api.model
    def create(self, vals):
        res = super(ResUsers, self).create(vals)

        # Assign groups if specified in vals
        if 'group_user_marketing' in vals:
            group_marketing = self.env.ref('vitech_bds_contact.group_user_marketing')
            if vals['group_user_marketing']:
                res.groups_id = [(4, group_marketing.id)]
            else:
                res.groups_id = [(3, group_marketing.id)]

        if 'group_user_sale' in vals:
            group_sale = self.env.ref('vitech_bds_contact.group_user_sale')
            if vals['group_user_sale']:
                res.groups_id = [(4, group_sale.id)]
            else:
                res.groups_id = [(3, group_sale.id)]

        return res


class CustomerShare(models.Model):
    _inherit = 'res.partner'

    @api.model
    def create(self, vals):
        res = super(CustomerShare, self).create(vals)
        current_user = self.env.user
        group_marketing = self.env.ref('vitech_bds_contact.group_user_marketing')
        group_sale = self.env.ref('vitech_bds_contact.group_user_sale')

        if current_user.has_group(group_marketing.id) and current_user.auto_share_customers:
            # Get one user from the sale group to share the customer
            sale_user = self.env['res.users'].search([('groups_id', '=', group_sale.id)], limit=1)
            if sale_user:
                res.sudo().write({'user_id': sale_user.id})

        return res
