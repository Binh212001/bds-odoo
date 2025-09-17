# -*- coding: utf-8 -*-
{
  'name': "Vitech RealEstate Project",

  'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

  'description': """
        Long description of module's purpose
    """,

  'author': "Vitech",
  'website': "https://www.yourcompany.com",

  # Categories can be used to filter modules in modules listing
  # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
  # for the full list
  'category': 'Uncategorized',
  'version': '0.1',

  # any module necessary for this one to work correctly
  'depends': ['base', 'mail', 'web', 'vitech_real_estate_core','vitech_notification','vitech_real_estate_theme'],

  # always loaded
  'data': [
    'data/ir_cron.xml',
    'security/ir.model.access.csv',
    'data/seq_real_estate_project.xml',
    'data/seq_real_estate_unit.xml',
    'data/seq_real_estate_locking.xml',
    'data/seq_real_estate_deposit.xml',
    'data/seq_real_estate_invoice.xml',
    'views/real_estate_project.xml',
    'views/real_estate_unit.xml',
    'views/real_estate_locking.xml',
    'views/real_estate_deposit.xml',
    'views/real_estate_invoice.xml',
    'views/real_estate_menu.xml',
    'views/real_estate_setting.xml',
    # 'views/districts_views.xml',
    # 'views/provinces_views.xml',
    # 'views/regions_views.xml',
    # 'views/wards_views.xml',
    # 'views/real_estate_setting_locking.xml',
    'views/vitech_real_estate_deposit_dashboard_views.xml',
    'views/vitech_project_mobile_views.xml',
    'views/templates.xml',
    'report/vitech_real_estate_deposit_statistics_views.xml',

  ],
  # only loaded in demonstration mode
  'demo': [
    'demo/demo.xml',
    'demo/project_data.xml',
    'demo/unit_data.xml',
  ],
  'assets': {
    'web.assets_backend': [
      'vitech_bds_project/static/src/js/*.js',
      'vitech_bds_project/static/src/xml/*.xml',
      'vitech_bds_project/static/src/**/*.xml',
      'vitech_bds_project/static/src/**/*.js',
      'vitech_bds_project/static/src/**/*.scss',
    ],

  },
  'auto_install': False,
}
