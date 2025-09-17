# -*- coding: utf-8 -*-
{
  'name': "Vitech Real Estate Contact",

  'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

  'description': """
        Long description of module's purpose
    """,

  'author': "My Company",
  'website': "https://www.yourcompany.com",

  # Categories can be used to filter modules in modules listing
  # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
  # for the full list
  'category': 'Uncategorized',
  'version': '0.1',

  # any module necessary for this one to work correctly
  'depends': ['base', 'vitech_vietnam_address', 'contacts', 'vitech_real_estate_core', 'vitech_real_estate_employee',
              'vitech_bds_project','mail'
              ],

  # always loaded
  'data': [

    'views/customer_share_view.xml',
    'wizard/share_customer_wizard_view.xml',
    # 'security/bds_res_partner_rule.xml',
    'security/ir.model.access.csv',
    'data/seq_real_estate_contact.xml',
    'data/res_partner_data.xml',
    'views/res_partner_bds_views.xml',
    'views/templates.xml',
    # 'views/res_partner_bds_views_old.xml',
    # 'views/customer_state_view.xml',
    'views/res_partnert_view_inherit.xml',
    'views/vitech_bds_contact_dashboard_views.xml',
    # 'views/real_estate_setting.xml',
    'report/vitech_bds_contact_dashboard.xml'

  ],
  'assets': {
    'web.assets_backend': [
      'vitech_bds_contact/static/src/**/*.js',
      'vitech_bds_contact/static/src/**/*.xml',
      'vitech_bds_contact/static/src/**/*.scss',
    ]
  },
  # only loaded in demonstration mode
  'demo': [
    # 'demo/demo.xml',
    # 'data/res_partner_data.xml',
  ],
  'auto_install': False
}
