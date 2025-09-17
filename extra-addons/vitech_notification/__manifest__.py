# -*- coding: utf-8 -*-
{
  'name': "Vitech Notifications",

  'summary': "Short (1 phrase/line) summary of the module's purpose",

  'description': """
Long description of module's purpose
    """,

  'author': "My Company",
  'website': "https://www.yourcompany.com",

  # Categories can be used to filter modules in modules listing
  # Check https://github.com/odoo/odoo/b
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  #
  # ob/15.0/odoo/addons/base/data/ir_module_category_data.xml
  # for the full list
  'category': 'Uncategorized',
  'version': '0.1',

  # any module necessary for this one to work correctly
  'depends': ['base','mail'],

  # always loaded
  'data': [
    'data/ir_cron.xml',
    'security/ir.model.access.csv',
    'views/views.xml',
    'views/templates.xml',
    'views/real_estate_notification.xml',
  ], 'assets': {
  'web.assets_backend': [
    'vitech_notification/static/src/**/*.js',
    'vitech_notification/static/src/**/*.xml',
    'vitech_notification/static/src/**/*.scss',
  ],
},
  # only loaded in demonstration mode
  'demo': [
    'demo/demo.xml',
  ],
}
