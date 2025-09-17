# -*- coding: utf-8 -*-
{
  'name': "Vitech Real Estate Shopping Carts",

  'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

  'description': """
        Long description of module's purpose
    """,

  'author': "Vitech BDS",
  'website': "https://www.yourcompany.com",

  # Categories can be used to filter modules in modules listing
  # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
  # for the full list
  'category': 'Uncategorized',
  'version': '0.1',

  # any module necessary for this one to work correctly
  'depends': ['base','vitech_real_estate_core','mail', 'vitech_bds_project'],

  # always loaded
  'data': [
    'security/ir.model.access.csv',
    'views/real_estate_cart_list_views.xml',
    'views/real_estate_shopping_carts_views.xml',
    'views/real_estate_unit_views.xml',
  ],
  'assets': {
    'web.assets_backend': [
      'vitech_bds_shopping_carts/static/src/**/*.js',
      'vitech_bds_shopping_carts/static/src/**/*.xml',
      'vitech_bds_shopping_carts/static/src/**/*.scss',
    ],
  },
  # only loaded in demonstration mode
  'demo': [
    'demo/demo.xml',
  ],
  'auto_install': True
}
